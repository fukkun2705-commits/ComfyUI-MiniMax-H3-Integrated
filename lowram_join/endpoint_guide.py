# Test08-K: endpoint guide routing for DaSiWa H3 Enhanced Upscale.
import json
from pathlib import Path

class H3UpscaleEndpointGuideTest08K:
    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {'scene_json': ('STRING', {'default': 'H3_Scene_Projects/Project01/scenes.json'})},
                'optional': {name: ('IMAGE', {'lazy': True}) for name in ('i2va_start', 'flf_start', 'flf_end')}}
    RETURN_TYPES = ('MINIMAX_H3_DIRECTOR_GUIDE',)
    RETURN_NAMES = ('director_guide',)
    FUNCTION = 'route'
    CATEGORY = 'MiniMax H3/Scene Settings'
    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float('nan')
    @staticmethod
    def _mode(scene_json):
        import folder_paths
        root = Path(folder_paths.get_input_directory()).resolve()
        path = (root / scene_json).resolve()
        if not path.is_relative_to(root):
            raise ValueError('Scene JSON must be inside ComfyUI/input/')
        with path.open('r', encoding='utf-8-sig') as f:
            mode = json.load(f).get('generation_mode', 'REF2VA')
        if mode not in ('REF2VA', 'T2VA', 'I2VA', 'FLF2VA'):
            raise ValueError(f'Unsupported generation_mode {mode!r}')
        return mode
    @staticmethod
    def _names(mode):
        return {'REF2VA': (), 'T2VA': (), 'I2VA': ('i2va_start',),
                'FLF2VA': ('flf_start', 'flf_end')}[mode]
    def check_lazy_status(self, scene_json, **kwargs):
        return [n for n in self._names(self._mode(scene_json)) if kwargs.get(n) is None]
    def route(self, scene_json, **kwargs):
        mode = self._mode(scene_json)
        names = self._names(mode)
        if any(kwargs.get(n) is None for n in names):
            raise ValueError(f'{mode}: required endpoint image missing: {names}')
        # DaSiWa reads only first_frame / last_frame from this runtime guide.
        # Empty dict means no endpoint pixels; original conditioning is unchanged.
        if mode == 'I2VA':
            guide = {'first_frame': kwargs['i2va_start']}
        elif mode == 'FLF2VA':
            guide = {'first_frame': kwargs['flf_start'], 'last_frame': kwargs['flf_end']}
        else:
            guide = {}
        print(f'[H3 Test08K Endpoint Guide] {mode}: first={"first_frame" in guide}; last={"last_frame" in guide}', flush=True)
        return (guide,)
