"""Face Refine subject selector for a shared KJNodes Set/Get connection."""

FR_SUBJECT_OPTIONS = (
    "largest_face",
    "smallest_face",
    "left_most",
    "right_most",
    "top_most",
    "bottom_most",
    "centre_most",
    "closest_to_xy",
    "detector_score",
)


class _SubjectComboType(str):
    """COMBO socket type; also match the legacy nine-option combo input."""

    def __ne__(self, other):
        if isinstance(other, list):
            return other != list(FR_SUBJECT_OPTIONS)
        return super().__ne__(other)


class H3FRSubjectSelect:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "select": (list(FR_SUBJECT_OPTIONS), {"default": "largest_face"}),
            }
        }

    RETURN_TYPES = (_SubjectComboType("COMBO"),)
    RETURN_NAMES = ("COMBO",)
    FUNCTION = "select_subject"
    CATEGORY = "MiniMax H3/Face Refine"

    def select_subject(self, select):
        if select not in FR_SUBJECT_OPTIONS:
            raise ValueError(f"Unknown Face Refine subject selection: {select!r}")
        return (select,)


NODE_CLASS_MAPPINGS = {"H3FRSubjectSelect": H3FRSubjectSelect}
NODE_DISPLAY_NAME_MAPPINGS = {"H3FRSubjectSelect": "H3 FR Subject Select"}
