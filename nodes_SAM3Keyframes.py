import torch

class H3MaskKeyframeSelect:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"images": ("IMAGE",), "interval": ("INT", {"default": 4, "min": 1, "max": 32})}}
    RETURN_TYPES = ("IMAGE", "H3_MASK_KEYFRAME_PLAN")
    RETURN_NAMES = ("images", "plan")
    FUNCTION = "select"
    CATEGORY = "H3/Enhancement"
    def select(self, images, interval):
        n = images.shape[0]
        if n < 1:
            raise ValueError("Empty image batch")
        ids = list(range(0, n, interval))
        if ids[-1] != n-1:
            ids.append(n-1)
        print(f"[H3 SAM3 Keyframes] {n} -> {len(ids)} frames, interval={interval}")
        return images.index_select(0, torch.tensor(ids, device=images.device)), (n, ids)

class H3MaskKeyframeExpand:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"masks": ("MASK",), "plan": ("H3_MASK_KEYFRAME_PLAN",)}}
    RETURN_TYPES = ("MASK",)
    RETURN_NAMES = ("masks",)
    FUNCTION = "expand"
    CATEGORY = "H3/Enhancement"
    def expand(self, masks, plan):
        n, ids = plan
        if masks.ndim != 3 or masks.shape[0] != len(ids):
            raise ValueError(f"SAM3 mask batch mismatch: {tuple(masks.shape)}, expected {len(ids)} masks")
        if len(ids) == n:
            return (masks,)
        out = masks.new_empty((n, *masks.shape[1:]))
        for j in range(len(ids)-1):
            a,b = ids[j:j+2]
            for i in range(a,b):
                out[i] = torch.lerp(masks[j], masks[j+1], (i-a)/(b-a))
        out[-1] = masks[-1]
        print(f"[H3 SAM3 Keyframes] expanded {len(ids)} -> {n} masks")
        return (out,)

NODE_CLASS_MAPPINGS = {"H3MaskKeyframeSelect": H3MaskKeyframeSelect, "H3MaskKeyframeExpand": H3MaskKeyframeExpand}
NODE_DISPLAY_NAME_MAPPINGS = {"H3MaskKeyframeSelect": "H3 SAM3 Keyframe Select", "H3MaskKeyframeExpand": "H3 SAM3 Keyframe Expand"}
