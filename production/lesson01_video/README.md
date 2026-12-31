# Lesson 1 video: set up and meet ChatGPT

This folder contains the source for the Lesson 1 video. It is for the instructor. Students do not
need it, and `Setup Course.cmd` does not install its tools.

The finished video, captions, and speech are not committed. They are build products.

| File | Purpose |
| --- | --- |
| `NARRATION.md` | Full script with times. Use it to review or to record your own voice |
| `lesson.py` | Narration and scenes. Edit the video here |
| `parts.py`, `charts.py`, `stage.html` | Drawing code for windows, charts, and motion |
| `demos.py`, `davis_viewer_template.html` | Create the example results from the course models and USGS |
| `capture.py`, `clip.py` | Capture web pages and the 3D fly-through |
| `build.py` | Record speech, render scenes, and write the MP4, captions, and chapters |

## What is real and what is drawn

- The GitHub and HEC pages are captures of the live pages on December 31, 2026.
- The ChatGPT app and File Explorer screens are simplified drawings. No one recorded the real app.
  The labels come from OpenAI's documentation on December 31, 2026.
- The setup and model-run messages come from the course scripts. Those scripts were not run on
  Windows for this video. The stated run times come from `docs/COURSE_SETUP_INSTRUCTOR.md`.
- The four example results were made with an AI agent, not with ChatGPT. The numbers come from
  `demos.py`. The video labels them as prepared examples.
- HEC-RAS was not run for this video. The Davis and Beaver Creek examples read model inputs only.
- The narrator is a synthetic voice (Kokoro, voice `af_heart`).

## Facts to check again before release

| Statement | Value on December 31, 2026 | Source |
| --- | --- | --- |
| Newest HEC-RAS on the HEC page | 7.0.2. Version 7.0.1 is under Archived Versions | [HEC](https://www.hec.usace.army.mil/software/hec-ras/download.aspx) |
| ChatGPT Plus price | $20 per month | [ChatGPT pricing](https://chatgpt.com/pricing) |
| Index scores at highest effort | Astra 61, Sol 54, Terra 47, Luna 24 (v5.1.1) | [Artificial Analysis](https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index) |
| Price per 1M tokens, input / output | $8 / $40, $2 / $10, $1 / $5, $0.10 / $0.50 | [OpenAI pricing](https://developers.openai.com/api/docs/pricing) |
| Plus messages per five hours | Astra 18-150, Sol 17-180, Terra 35-285, Luna 350-3,000 | [Plan usage](https://learn.chatgpt.com/docs/pricing) |
| Default permission mode | Approve for me | [Permission modes](https://learn.chatgpt.com/codex/permission-modes) |
| Suggested first model | GPT-6.2 Sol | [Model selection](https://learn.chatgpt.com/codex/model-selection) |

The model names, scores, and prices appear in this video because the lesson compares them. The
course tools still do not call an LLM service or need an API key.

## Example results

- Davis: 132 pipes, 133 nodes, 15.3 miles. Eight pipes have a downstream invert above the upstream
  invert. This is a geometry finding, not a judgment that the model is wrong.
- Beaver Creek: ground at river station 5.41 from the geometry HDF. The 217.8 ft water level is
  observed data in `BEAVCREK.f01`, not a computed result.
- Flood example: USGS 07375500, 87 annual peaks from 1939 to 2025. The fit is log-Pearson type 3 by
  the method of moments with station skew. It is not a Bulletin 17C analysis. One 1921 entry has no
  flow value and is excluded.

## Build it again

Use a separate Python 3.13 environment with FFmpeg and Chromium. Do not add these packages to
`requirements.txt`: `playwright`, `kokoro-onnx`, `soundfile`, `h5py`, `pandas`, `scipy`, `rasterio`,
and `pillow`. The scripts expect Chromium at `/opt/pw-browsers/chromium`. Download
`kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx releases, and `three.module.min.js`
from the `three` npm package, version 0.170.0.

```text
python demos.py <data folder> <three.module.min.js> <assets>
python capture.py <assets>
python clip.py <assets>/davis_storm_system_3d.html <assets>/clip
python build.py <assets> <voice folder> <build> speech
python build.py <assets> <voice folder> <build> frames
python build.py <assets> <voice folder> <build> final
```

To change one scene, edit `lesson.py`, then add its scene name after `frames`. To use a real screen
recording, replace the scene's MP4 in `<build>/scenes` with a clip of the same length, 1920 x 1080 at
30 frames per second, H.264. Then run `final`.
