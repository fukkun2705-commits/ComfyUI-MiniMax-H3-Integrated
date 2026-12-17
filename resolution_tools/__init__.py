"""Standalone UI tools; no video-processing code or external-node changes."""
class _H3UIOnly:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}
    RETURN_TYPES = ()
    FUNCTION = "noop"
    CATEGORY = "H3/Tools"
    def noop(self):
        return ()

class H3ResolutionCalculatorLauncher(_H3UIOnly):
    DESCRIPTION = "Open the local resolution and scale calculator in a new browser tab."

class H3RTXVSRModeSwitch(_H3UIOnly):
    DESCRIPTION = "Toggle the V2 RTX VSR node and multiplier node together. No video processing."

NODE_CLASS_MAPPINGS = {
    "H3ResolutionCalculatorLauncher": H3ResolutionCalculatorLauncher,
    "H3RTXVSRModeSwitch": H3RTXVSRModeSwitch,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "H3ResolutionCalculatorLauncher": "H3 Resolution Calculator",
    "H3RTXVSRModeSwitch": "RTX VSR ON / OFF",
}

