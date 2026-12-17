"""Experimental disk-backed linear IMAGE join for H3. No model dependencies."""
import os
import shutil
import tempfile
from pathlib import Path
import math
import torch


def cache_root():
    custom = os.environ.get('H3_JOIN_CACHE_DIR')
    if not custom:
        config = Path(__file__).with_name('cache_path.txt')
        if config.is_file():
            custom = config.read_text(encoding='utf-8-sig').strip()
    if custom:
        p = Path(custom).expanduser()
    else:
        import folder_paths
        p = Path(folder_paths.get_temp_directory()) / 'h3_lowram_join'
    p.mkdir(parents=True, exist_ok=True)
    return p


class H3DiskCrossFadeImages:
    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {
            'images_1': ('IMAGE',), 'images_2': ('IMAGE',),
            'interpolation': (['linear'],),
            'transition_start_index': ('INT', {'default': -22, 'min': -4096, 'max': 4096}),
            'transitioning_frames': ('INT', {'default': 22, 'min': 0, 'max': 4096}),
            'start_level': ('FLOAT', {'default': 0.0, 'min': 0., 'max': 1., 'step': .01}),
            'end_level': ('FLOAT', {'default': 1.0, 'min': 0., 'max': 1., 'step': .01}),
        }}
    RETURN_TYPES = ('IMAGE',)
    FUNCTION = 'join'
    CATEGORY = 'MiniMax H3/Experimental Low RAM'

    @torch.no_grad()
    def join(self, images_1, images_2, interpolation, transition_start_index,
             transitioning_frames, start_level, end_level):
        a, b = images_1, images_2
        if interpolation != 'linear':
            raise ValueError('Only linear interpolation is supported by this test node.')
        if a.ndim != 4 or b.ndim != 4 or a.shape[1:] != b.shape[1:]:
            raise ValueError('H3 disk join requires matching BHWC image dimensions.')
        if a.dtype != torch.float32 or b.dtype != torch.float32:
            raise ValueError(f'H3 disk join expects float32 IMAGE, got {a.dtype} / {b.dtype}.')
        start = int(transition_start_index)
        if start < 0:
            start += len(a)
        if not 0 <= start <= len(a):
            raise ValueError('Transition start index out of range.')
        overlap = min(int(transitioning_frames), len(a) - start, len(b))
        if overlap < 0:
            raise ValueError('Negative overlap.')
        shape = (start + len(b), *a.shape[1:])
        numel = math.prod(shape)
        nbytes = numel * 4
        root = cache_root()
        free = shutil.disk_usage(root).free
        if free < nbytes + 5 * 1024**3:
            raise RuntimeError(f'H3 disk join: insufficient disk space at {root}: need {nbytes/1024**3:.2f} GiB plus 5 GiB headroom, free {free/1024**3:.2f} GiB.')
        fd, path = tempfile.mkstemp(prefix='join_', suffix='.f32', dir=root)
        os.close(fd)
        out = None
        try:
            # Shared file mapping: normal CPU IMAGE tensor with file-backed storage.
            with open(path, 'r+b') as f:
                f.truncate(nbytes)
            out = torch.from_file(path, shared=True, size=numel, dtype=torch.float32).view(shape)
            # Bounded copies; do not create another complete concatenated tensor.
            block = max(1, min(8, (64 * 1024**2) // (math.prod(shape[1:]) * 4)))
            def copy(dst, src):
                for i in range(0, len(src), block):
                    dst[i:i+block].copy_(src[i:i+block])
            copy(out[:start], a[:start])
            alphas = torch.linspace(start_level, end_level, overlap, dtype=torch.float32, device='cpu')
            for i, alpha in enumerate(alphas):
                # Same arithmetic order as the linear KJ crossfade.
                x = a[start+i].to('cpu')
                y = b[i].to('cpu')
                out[start+i].copy_((1-alpha)*x + alpha*y)
            copy(out[start+overlap:], b[overlap:])
            print(f'[H3 Disk CrossFade] {len(a)} + {len(b)} -> {len(out)}f; overlap={overlap}f; float32 SSD={nbytes/1024**3:.2f} GiB; {path}', flush=True)
            return (out,)
        except BaseException:
            del out
            try:
                os.unlink(path)
            except OSError:
                pass
            raise

NODE_CLASS_MAPPINGS = {'H3DiskCrossFadeImages': H3DiskCrossFadeImages}
NODE_DISPLAY_NAME_MAPPINGS = {'H3DiskCrossFadeImages': 'H3 Disk CrossFade (Float32 / Test)'}


class H3AudioRefineMasterControlTest07:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"enabled": ("BOOLEAN", {"default": False})}}
    RETURN_TYPES = ("BOOLEAN",)
    RETURN_NAMES = ("enabled",)
    FUNCTION = "run"
    CATEGORY = "MiniMax H3/Audio Refine"
    def run(self, enabled=False):
        print(f"[H3 Audio Refine Master] enabled={bool(enabled)}", flush=True)
        return (bool(enabled),)

class H3AudioRefineLazyLatentSwitchTest07:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"original": ("LATENT", {"lazy": True}), "refined": ("LATENT", {"lazy": True}), "enabled": ("BOOLEAN", {"default": False})}}
    RETURN_TYPES = ("LATENT",)
    RETURN_NAMES = ("latent",)
    FUNCTION = "select"
    CATEGORY = "MiniMax H3/Audio Refine"
    def check_lazy_status(self, enabled, original=None, refined=None):
        key = "refined" if enabled else "original"
        return [key] if (refined if enabled else original) is None else []
    def select(self, enabled, original=None, refined=None):
        print(f"[H3 Audio Refine Switch] {'ON' if enabled else 'OFF'}", flush=True)
        return (refined if enabled else original,)

class H3ClipTotalIntegerControlTest07:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"value": ("INT", {"default": 7, "min": 1, "max": 7, "step": 1})}}
    RETURN_TYPES = ("FLOAT",)
    RETURN_NAMES = ("FLOAT",)
    FUNCTION = "run"
    CATEGORY = "MiniMax H3/Duration"
    def run(self, value):
        return (float(max(1, min(7, int(value)))),)

NODE_CLASS_MAPPINGS.update({"H3AudioRefineMasterControlTest07": H3AudioRefineMasterControlTest07, "H3AudioRefineLazyLatentSwitchTest07": H3AudioRefineLazyLatentSwitchTest07, "H3ClipTotalIntegerControlTest07": H3ClipTotalIntegerControlTest07})
NODE_DISPLAY_NAME_MAPPINGS.update({"H3AudioRefineMasterControlTest07": "Use Audio Refine", "H3AudioRefineLazyLatentSwitchTest07": "H3 Lazy Audio Refine Latent Switch", "H3ClipTotalIntegerControlTest07": "Use Clip Total (Integer)"})


# Test08: immutable disk segments; no in-place change of cached IMAGE tensors.
from dataclasses import dataclass
from datetime import datetime
import time

SEQ = 'H3_DISK_SEQUENCE'

def stamp():
    return datetime.now().astimezone().isoformat(timespec='seconds')

@dataclass(frozen=True)
class Segment:
    path: str
    file_frames: int
    start: int
    count: int

@dataclass(frozen=True)
class DiskSequence:
    dims: tuple
    segments: tuple
    @property
    def shape(self):
        return (sum(s.count for s in self.segments), *self.dims)
    def __len__(self):
        return self.shape[0]

def prefix(seq, n):
    out=[]
    for s in seq.segments:
        k=min(n,s.count)
        if k: out.append(Segment(s.path,s.file_frames,s.start,k))
        n-=k
        if n==0: break
    if n: raise ValueError('prefix exceeds sequence')
    return tuple(out)

def mapped(s,dims):
    return torch.from_file(s.path, shared=False, size=s.file_frames*math.prod(dims), dtype=torch.float32).view(s.file_frames,*dims)

def read_range(seq, start, count):
    # Only the short overlap is read into ordinary RAM.
    out=torch.empty((count,*seq.dims),dtype=torch.float32)
    pos=0; done=0
    for s in seq.segments:
        lo=max(start,pos); hi=min(start+count,pos+s.count)
        if hi>lo:
            src=mapped(s,seq.dims)
            out[done:done+hi-lo].copy_(src[s.start+lo-pos:s.start+hi-pos]); del src
            done+=hi-lo
        pos+=s.count
        if done==count: break
    if done!=count: raise RuntimeError('Incomplete disk sequence read')
    return out

def allocate(frames,dims):
    root=cache_root(); size=frames*math.prod(dims)*4
    if shutil.disk_usage(root).free < size+5*1024**3:
        raise RuntimeError(f'H3 Test08: insufficient SSD space for {size/1024**3:.2f} GiB + 5 GiB headroom in {root}')
    fd,path=tempfile.mkstemp(prefix='test08_',suffix='.f32',dir=root)
    try:
        with os.fdopen(fd,'wb') as f: f.truncate(size)
        out=torch.from_file(path,shared=True,size=frames*math.prod(dims),dtype=torch.float32).view(frames,*dims)
    except BaseException:
        try: os.unlink(path)
        except OSError: pass
        raise
    return path,out

def bounded_copy(dst,src):
    block=max(1,min(8,(64*1024**2)//(math.prod(dst.shape[1:])*4)))
    for i in range(0,len(src),block): dst[i:i+block].copy_(src[i:i+block])

class H3ClipCrossFadeControl:
    """A dropdown with a STRING output, compatible with existing Set/Get nodes."""
    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {'setting': (['AUTO', 'ON', 'OFF'], {'default': 'AUTO'})}}
    RETURN_TYPES = ('STRING',)
    RETURN_NAMES = ('crossfade_mode',)
    FUNCTION = 'run'
    CATEGORY = 'MiniMax H3/Clip Control'

    def run(self, setting='AUTO'):
        if setting not in ('AUTO', 'ON', 'OFF'):
            raise ValueError(f'Invalid Clip CrossFade setting: {setting!r}')
        return (setting,)


class H3SegmentCrossFadeFirst:
    @classmethod
    def INPUT_TYPES(cls):
        spec = H3DiskCrossFadeImages.INPUT_TYPES()
        # Both inputs are optional to preserve older workflows.
        spec['optional'] = {
            'scene_json': ('STRING', {'forceInput': True}),
            'crossfade_mode': ('STRING', {'forceInput': True}),
        }
        return spec

    @staticmethod
    def _scene_mode(scene_json):
        if scene_json is None:
            return None
        from ..mode_router import _mode
        return _mode(scene_json)

    @classmethod
    def IS_CHANGED(cls, scene_json=None, **kwargs):
        # Scene Editor may rewrite generation_mode without changing the path.
        mode = cls._scene_mode(scene_json)
        return mode if mode is not None else 'manual'

    @classmethod
    def _crossfade_levels(cls, scene_json, start_level, end_level, crossfade_mode=None):
        mode = cls._scene_mode(scene_json)
        if crossfade_mode is None:
            # Previous I2VA-auto workflow and older manual workflows stay compatible.
            if mode == 'I2VA':
                return mode, 0.0, 0.0
            return mode, start_level, end_level
        if crossfade_mode == 'AUTO':
            if mode is None:
                raise ValueError('Clip CrossFade AUTO requires a connected Scene Project JSON Path.')
            enabled = mode not in ('I2VA', 'T2VA')
        elif crossfade_mode == 'ON':
            enabled = True
        elif crossfade_mode == 'OFF':
            enabled = False
        else:
            raise ValueError(f'Invalid Clip CrossFade setting: {crossfade_mode!r}')
        # Only the blend coefficients change. Overlap, frame count and audio stay unchanged.
        return mode, 0.0, 1.0 if enabled else 0.0

    RETURN_TYPES=(SEQ,)
    RETURN_NAMES=('sequence',)
    FUNCTION='join'
    CATEGORY='MiniMax H3/Experimental Low RAM'
    @torch.no_grad()
    def join(self,images_1,images_2,interpolation,transition_start_index,transitioning_frames,start_level,end_level,scene_json=None,crossfade_mode=None):
        mode, start_level, end_level = self._crossfade_levels(scene_json, start_level, end_level, crossfade_mode)
        if mode is not None or crossfade_mode is not None:
            suffix = '' if crossfade_mode is None else f'; setting={crossfade_mode}'
            print(f'[H3 Clip CrossFade] mode={mode or "manual"}; start_level={start_level:.2f}; end_level={end_level:.2f}{suffix}', flush=True)
        t=time.perf_counter(); a,b=images_1,images_2
        if interpolation!='linear' or b.ndim!=4 or b.dtype!=torch.float32: raise ValueError('Test08 requires linear float32 BHWC')
        dims=tuple(b.shape[1:]); prior=isinstance(a,DiskSequence)
        if tuple(a.shape[1:])!=dims or (not prior and (a.ndim!=4 or a.dtype!=torch.float32)): raise ValueError('Test08 image shape/dtype mismatch')
        start=int(transition_start_index)
        if start<0: start+=len(a)
        if not 0<=start<=len(a): raise ValueError('Transition start index out of range')
        overlap=min(int(transitioning_frames),len(a)-start,len(b))
        if overlap<0 or len(b)==0: raise ValueError('Invalid overlap or empty clip')
        # Same output size and arithmetic as Test07B. A prior immutable prefix is referenced, never rewritten.
        offset=0 if prior else start
        frames=offset+len(b)
        path,out=allocate(frames,dims)
        try:
            if not prior: bounded_copy(out[:start],a[:start])
            alphas=torch.linspace(start_level,end_level,overlap,dtype=torch.float32,device='cpu')
            # Read one previous frame at a time, avoiding a full overlap allocation.
            for i,alpha in enumerate(alphas):
                x=read_range(a,start+i,1)[0] if prior else a[start+i].to('cpu')
                y=b[i].to('cpu')
                out[offset+i].copy_((1-alpha)*x+alpha*y)
            bounded_copy(out[offset+overlap:],b[overlap:])
            seg=Segment(path,frames,0,frames)
            seq=DiskSequence(dims,(prefix(a,start) if prior else ())+(seg,))
            del out
            print(f'[H3 Test08 Segment Join] {stamp()} {len(a)} + {len(b)} -> {len(seq)}f; overlap={overlap}f; wrote={frames*math.prod(dims)*4/1024**3:.2f} GiB; elapsed={time.perf_counter()-t:.2f}s; {path}',flush=True)
            return (seq,)
        except BaseException:
            del out
            try: os.unlink(path)
            except OSError: pass
            raise

class H3SegmentCrossFadeNext(H3SegmentCrossFadeFirst):
    @classmethod
    def INPUT_TYPES(cls):
        spec=super().INPUT_TYPES(); spec['required']['images_1']=(SEQ,); return spec

class H3SegmentAudioAlign:
    @classmethod
    def INPUT_TYPES(cls): return {'required':{'images':(SEQ,), 'audio':('AUDIO',)}}
    RETURN_TYPES=('AUDIO',); RETURN_NAMES=('audio',); FUNCTION='align'; CATEGORY='MiniMax H3/Experimental Low RAM'
    def align(self,images,audio):
        # Identical to existing H3ClipJoinAudioAlign in provided Integrated source.
        fps=24.; frames=int(images.shape[0]); sr=int(audio['sample_rate']); samples=audio['waveform']
        if not torch.is_tensor(samples) or samples.ndim!=3: raise ValueError('Clip Join Audio Align: expected AUDIO waveform [B,C,S].')
        target=round(frames*sr/fps); have=int(samples.shape[-1]); difference=abs(target-have)
        if difference>round(1.5*sr/fps): raise ValueError(f'Clip Join Audio Align: {difference/sr*1000:.2f}ms difference exceeds 1.5-frame per-join safety limit (frames={frames}, samples={have}, sr={sr}); check join wiring.')
        if target<=0 or have<=0: raise ValueError('Clip Join Audio Align: empty audio or video.')
        if difference:
            updated=torch.nn.functional.interpolate(samples.float(),size=target,mode='linear',align_corners=False).to(samples.dtype)
            print(f'[H3ClipJoinAudioAlign] Joined {frames}f @24fps: audio {have} -> {target} samples ({(target-have)/sr*1000:+.2f}ms at this boundary)',flush=True)
        else: updated=samples
        result=dict(audio); result['waveform']=updated; return (result,)

class H3SegmentMaterialize:
    @classmethod
    def INPUT_TYPES(cls): return {'required':{'sequence':(SEQ,)}}
    RETURN_TYPES=('IMAGE',); FUNCTION='run'; CATEGORY='MiniMax H3/Experimental Low RAM'
    @torch.no_grad()
    def run(self,sequence):
        t=time.perf_counter(); seq=sequence
        if len(seq.segments)==1 and seq.segments[0].count==seq.segments[0].file_frames and seq.segments[0].start==0:
            out=mapped(seq.segments[0],seq.dims); written=0
        else:
            path,out=allocate(len(seq),seq.dims); pos=0
            try:
                for s in seq.segments:
                    src=mapped(s,seq.dims); bounded_copy(out[pos:pos+s.count],src[s.start:s.start+s.count]); del src; pos+=s.count
                if pos!=len(seq): raise RuntimeError('Incomplete materialization')
            except BaseException:
                del out
                try: os.unlink(path)
                except OSError: pass
                raise
            written=len(seq)*math.prod(seq.dims)*4
        print(f'[H3 Test08 Final Materialize] {stamp()} frames={len(seq)}; wrote={written/1024**3:.2f} GiB; elapsed={time.perf_counter()-t:.2f}s',flush=True)
        return (out,)

class H3TimingImageStart:
    @classmethod
    def INPUT_TYPES(cls): return {'required':{'images':('IMAGE',)}}
    RETURN_TYPES=('IMAGE','H3_TIMING_TOKEN'); RETURN_NAMES=('images','timer'); FUNCTION='run'; CATEGORY='MiniMax H3/Diagnostics'
    def run(self,images):
        print(f'[H3 Test08 RTX stage START] {stamp()}',flush=True); return (images,time.perf_counter())

class H3TimingImageEnd:
    @classmethod
    def INPUT_TYPES(cls): return {'required':{'images':('IMAGE',),'timer':('H3_TIMING_TOKEN',)}}
    RETURN_TYPES=('IMAGE',); FUNCTION='run'; CATEGORY='MiniMax H3/Diagnostics'
    def run(self,images,timer):
        print(f'[H3 Test08 RTX stage END] {stamp()} elapsed={time.perf_counter()-timer:.2f}s (includes scheduling; cached runs may be misleading)',flush=True); return (images,)

class H3TimingVideoStart:
    @classmethod
    def INPUT_TYPES(cls): return {'required':{'video':('VIDEO',)}}
    RETURN_TYPES=('VIDEO',); FUNCTION='run'; CATEGORY='MiniMax H3/Diagnostics'
    def run(self,video):
        print(f'[H3 Test08 SaveVideo START marker] {stamp()}',flush=True); return (video,)

for cls in (H3ClipCrossFadeControl,H3SegmentCrossFadeFirst,H3SegmentCrossFadeNext,H3SegmentAudioAlign,H3SegmentMaterialize,H3TimingImageStart,H3TimingImageEnd,H3TimingVideoStart):
    NODE_CLASS_MAPPINGS[cls.__name__]=cls
    NODE_DISPLAY_NAME_MAPPINGS[cls.__name__]=cls.__name__


from .endpoint_guide import H3UpscaleEndpointGuideTest08K
NODE_CLASS_MAPPINGS["H3UpscaleEndpointGuideTest08K"] = H3UpscaleEndpointGuideTest08K
NODE_DISPLAY_NAME_MAPPINGS["H3UpscaleEndpointGuideTest08K"] = "H3 Upscale Endpoint Guide (Test08-K)"
