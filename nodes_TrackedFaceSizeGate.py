"""Independent test gate using the actual tracked subject's public transform output."""
import math
import time


def _decision(transform, threshold, total):
    # face_rect is xywh in crop canvas coordinates. Invert the crop scaling
    # to recover the exact smoothed subject height in source pixels.
    if not isinstance(transform, dict):
        return True, 'uncertain: missing transform; keep refine'
    try:
        boxes = transform['boxes']
        rects = transform['face_rect']
        detected = transform['detected']
        absent = transform['absent']
        source = transform['source']
        canvas_h = float(transform['canvas'][1])
        if (total <= 0 or int(transform['source_frames']) != total or
            int(transform['frames']) != total or list(source) != list(range(total)) or
            any(len(x) != total for x in (boxes, rects, detected, absent)) or
            canvas_h <= 0 or not math.isfinite(canvas_h)):
            return True, 'uncertain: incomplete tracked frames; keep refine'
        heights = []
        for i, (box, rect, hit, missing) in enumerate(zip(boxes, rects, detected, absent)):
            if not hit or missing:
                return True, f'uncertain: tracked subject missing on frame {i+1}/{total}; keep refine'
            h = float(rect[3]) * float(box[3]) / canvas_h
            if not math.isfinite(h) or h <= 0:
                return True, 'uncertain: invalid tracked height; keep refine'
            heights.append(h)
        lo, mean, hi = min(heights), sum(heights)/len(heights), max(heights)
        use = lo < threshold
        return use, (f'tracked subject {total}/{total}, min={lo:.1f}px mean={mean:.1f}px '
                     f'max={hi:.1f}px threshold={threshold}px; ' + ('refine' if use else 'skip'))
    except (KeyError, IndexError, TypeError, ValueError, OverflowError):
        return True, 'uncertain: unsupported transform; keep refine'


class H3FaceSizeGateTest:
    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {'images': ('IMAGE',), 'presence_refine': ('BOOLEAN',),
                            'face_confidence': ('FLOAT', {'default': .35, 'min': .01, 'max': 1., 'step': .01}),
                            'skip_face_height_px': ('INT', {'default': 120, 'min': 0, 'max': 2048, 'step': 1})},
                'optional': {'transform': ('H3FACEXFORM', {'lazy': True})}}
    RETURN_TYPES = ('BOOLEAN', 'STRING')
    RETURN_NAMES = ('use_refine', 'report')
    FUNCTION = 'check'
    CATEGORY = 'H3/Enhancement'

    def check_lazy_status(self, images, presence_refine, face_confidence, skip_face_height_px, transform=None):
        if presence_refine and skip_face_height_px > 0 and transform is None:
            return ['transform']
        return []

    def check(self, images, presence_refine, face_confidence, skip_face_height_px, transform=None):
        start = time.perf_counter()
        if not presence_refine:
            use, report = False, 'presence gate OFF; skip without tracking'
        elif skip_face_height_px == 0:
            use, report = True, 'size gate disabled; preserve presence decision'
        else:
            use, report = _decision(transform, skip_face_height_px, int(images.shape[0]))
        report += f'; input={images.shape[2]}x{images.shape[1]}; gate_elapsed={time.perf_counter()-start:.3f}s'
        print(f'[H3 Face Size Gate] {"REFINE" if use else "BYPASS"}: {report}', flush=True)
        return (use, report)


NODE_CLASS_MAPPINGS = {'H3FaceSizeGateTest': H3FaceSizeGateTest}
NODE_DISPLAY_NAME_MAPPINGS = {'H3FaceSizeGateTest': 'H3 Face Size Gate (Tracked Subject)'}
