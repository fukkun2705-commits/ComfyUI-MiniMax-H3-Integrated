# Face and Latent Upscale Controls

This component is installed together with ComfyUI-MiniMax-H3-Integrated. See the [root README](../README.md); do not install it separately.

H3FacePresenceGate and the lazy switches help bypass unnecessary Face Refine processing, retaining the original frames when refinement is skipped. Master switches control Face Refine and Latent Upscale. V2 combines these controls with the dedicated face-size gate and subject-selection controls in the integrated package.

The face-presence decision requires a valid face detector; person detection alone does not safely establish a face. Install ComfyUI-H3-FaceRefine and ComfyUI-H3-FaceRefine-Plus separately and obtain the detector/checkpoint models listed in the V2 workflow.

Legacy latent-upscale helper classes remain available for earlier workflows. V2 uses DaSiWa’s 2D Latent Upscale + Pass2 path and does not require the separate 3D Latent Upscaler custom node.
