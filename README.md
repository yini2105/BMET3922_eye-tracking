# Pupil Lab: Mac camera proof of concept

The app files are in `pupil_prototype/`. From the repository root, start the local server with `cd pupil_prototype && python3 -m http.server 8765 --bind 127.0.0.1`, then open http://localhost:8765. Safari or Chrome can request camera access from localhost. Select Start camera and approve the browser/macOS camera prompt. A standard USB camera appears after macOS recognises it. Microphone access is never requested.

## First demonstration
1. Select Synthetic test. Calibrate while the target is Centred.
2. Select Small sweep, then Large sweep. The live detector should follow the pupil and cross the 1 mm demonstration limit (synthetic scale 20 px/mm) on the large sweep.
3. Select Eye closed. The state should become Tracking unavailable.
4. Start camera. Draw a rectangle around ONE eye, leaving space for pupil motion but excluding eyebrow, hair and glasses frames. The pupil should be several pixels wide.
5. Adjust Darkness cutoff until a green circle follows the pupil. Hold still and calibrate. Calibration rejects motion greater than 3 source pixels across 30 valid frames.
6. Move the eye or artificial target, cover the camera, and recover. Stop releases the camera. Export session CSV saves numeric measurements only.

For the most controllable first camera test, point a USB camera at the animated target on a separate screen or a printed pupil. A built-in laptop camera can observe your face but cannot point at its own screen. Ordinary room-light webcams may not distinguish a dark iris from a pupil. Use diffuse visible light, a stable mount and a close, sharp view. Avoid assuming that a detected dark region is anatomically correct: inspect the overlay.

## What this demonstrates
Local camera frames, manual eye-region selection, dark compact-region detection, baseline-relative 2D motion, explicit unavailable states, a displacement graph and a numeric log. No external scripts or remote services are used. This is classical image processing, not ML. The synthetic target passes actual generated pixels through the same detector; its programmed coordinates are not fed to the analysis.

## Limits
Raw coordinates are source-camera pixels. Calibrated millimetres estimate 2D image-plane displacement, not gaze angles. Head or camera motion will also change coordinates. This is not validated for clinical decisions, blinks, all eye colours, glasses or ocular disease. A compact dark artifact may produce a false detection. Stale video triggers unavailable after 750 ms (a prototype setting, not a clinical latency target). Frame rate is processed callback frequency, not a 120 Hz guarantee. Analysis time covers crop and segmentation only, not exposure, buffering, display delay or total response latency. Browser suspension can prevent timely alerts. The chart displays the last 240 processed frames, not a fixed time window. The log retains at most 100,000 records in memory.

Calibration clears when camera/region/cutoff changes or the page is hidden. Temporary tracking loss preserves the baseline: confirm unchanged geometry before resuming. Switching camera requires Start camera again. No treatment-control interface exists.

## Restart the local server
From the repository root run `cd pupil_prototype && python3 -m http.server 8765 --bind 127.0.0.1`, then open http://localhost:8765. Stop the server with Control-C. Python 3 must be installed. The `start.command` launcher is in `pupil_prototype/`.

Reference: https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia


## Circular tolerance and initial centre
Select the eye and click Set initial centre. Thirty stable frames fix the centre of the tolerance circle. Euclidean distance from that centre controls the warning in every direction. At or inside the circle is acceptable. Outside triggers the visual and enabled audible alarm immediately. Re-entering clears the alarm without hysteresis. The baseline remains fixed until recalibrated.

The two-endpoint workflow has been removed. Camera mode initially uses a clearly labelled 20-pixel radius. Under Camera scale (one-time setup), enter an independently measured source-pixels-per-mm value for the same resolution, zoom and eye/target distance. Apply it, then set the initial centre. The default radius is then 1 mm (adjustable). Initial centre calibration alone cannot establish physical scale. Camera restarts clear scale to prevent silent reuse with different geometry. The field retains the last entered value for convenient reapplication after verification.

Synthetic mode has a defined scale of 20 px/mm, not a physical screen measurement. Its horizontal, vertical and diagonal sweeps all pass through the image detector. Units and scale appear in exported CSV. The shaded circle stays centred on the baseline, while the green pupil marker moves independently.

Enable alarm sound to unlock browser audio. A repeating tone indicates excessive displacement; a lower tone indicates tracking loss after baseline calibration. Mute does not affect visual warnings. Test sound checks the audio path. Image-plane millimetres are not validated 3D ocular or tumour displacement.
