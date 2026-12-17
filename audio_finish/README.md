# Light Audio Finish

This component is installed together with ComfyUI-MiniMax-H3-Integrated. See the [root README](../README.md); do not install it separately.

H3LightAudioFinish is a lightweight, non-generative audio post-process. It can apply a high-shelf filter and gentle peak protection without changing the audio sample rate, channel count or duration. It cannot recover missing source detail or repair baked-in distortion.

Default values: enabled, +1.5 dB at 4000 Hz, peak ceiling 0.98, mix 0.85. Disable it to pass the input through unchanged. SciPy and NumPy are used for the high-shelf filter; see the root README if either is missing. Compare with OFF if the audio sounds harsh.
