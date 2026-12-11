"""Runtime self-check for the openvino-ai-plugins-gimp snap.

Run as `openvino-ai-plugins-gimp.self-check`. This is NOT a model installer
for GIMP. Under strict confinement this command runs as the
openvino-ai-plugins-gimp snap and writes to
~/snap/openvino-ai-plugins-gimp/common, while the plugins run inside the GIMP
snap and read from ~/snap/gimp/common. GIMP cannot see anything this command
installs. Models for GIMP must be installed from GIMP itself:
Layer -> OpenVINO AI Plugins -> Image Generation -> Model Management.

What a plain run checks (inside THIS snap's confinement only):
  - the bundled Python stack imports (gimpopenvino, the model manager, and the
    OpenVINO packages staged from openvino-toolkit-2404);
  - first-run setup (complete_install, run by the command-chain before this
    script) wrote the config and the bundled semseg/superresolution weights;
  - which OpenVINO devices (CPU/GPU/NPU) are usable from this snap.

What it does NOT check: whether GIMP is correctly integrated with the snap.
It does not exercise the gimp-plugins content interface, the GIMP snap's
confinement, the plugin wrappers, or plugin loading inside GIMP. A passing
self-check is not evidence that the plugins work in GIMP.
"""

import argparse
import json
import os
import sys
import traceback

from gimpopenvino.install_utils import base_model_dir
from gimpopenvino.plugins.openvino_utils.tools.tools_utils import config_path_dir

GIMP_NOTICE = (
    "NOTE: this is a self-check of the openvino-ai-plugins-gimp snap runtime.\n"
    "It does not install models for GIMP and does not verify GIMP integration.\n"
    "Install models from GIMP: Layer -> OpenVINO AI Plugins -> Image Generation\n"
    "-> Model Management."
)

# --install-model exists only for the Checkbox provider in this repo
# (checkbox/.../units/jobs.pxu), which runs on real lab hardware.
#
# Motivation: it is the only test that drives the plugins' ModelManager
# end-to-end on lab hardware (Hugging Face download, install into the weights
# directory and the installed-model bookkeeping) under this snap's
# confinement. It replaces the old interactive model-setup menu, which the
# Checkbox job drove by piping menu numbers into stdin.
#
# Scope: it proves the ModelManager can install a model from inside the
# openvino-ai-plugins-gimp snap. The model lands in this snap's
# $SNAP_USER_COMMON, which GIMP cannot read, so it says NOTHING about whether
# GIMP is correctly integrated with the snap or can use the model.
#
# The model is deliberately restricted to sd_15_scribble (Stable Diffusion 1.5
# ControlNet: Scribble) because it is small. Other models have run 16 GiB lab
# machines out of memory during install, so do not widen this list without
# re-validating memory use on lab hardware.
CHECKBOX_TEST_MODELS = ["sd_15_scribble"]


def print_devices():
    config_file = os.path.join(config_path_dir, "gimp_openvino_config.json")
    with open(config_file) as f:
        config = json.load(f)
    devices = config.get("supported_devices", [])
    print(f"Config: {config_file}")
    print(f"Supported OpenVINO devices: {', '.join(devices) or 'none'}")


def install_model(model_id):
    # Imported here so a plain self-check does not pay the import cost of the
    # model manager's heavy dependencies unless a model is requested.
    from gimpopenvino.plugins.openvino_utils.tools.model_manager import ModelManager

    weight_path = os.path.join(base_model_dir, "weights")
    tmp_working_dir = os.path.join(weight_path, "..", "mms_tmp")
    os.makedirs(tmp_working_dir, exist_ok=True)
    os.chdir(tmp_working_dir)

    model_manager = ModelManager(weight_path)
    model_manager.show_hf_download_tqdm = True

    print(f"Installing {model_id} (Checkbox test only, not usable by GIMP)...")
    if not model_manager.install_model(model_id):
        summary, details = model_manager.get_error_details(model_id)
        print(f"Failed to install {model_id}: {summary}", file=sys.stderr)
        if details and details != "None":
            print(details, file=sys.stderr)
        return False
    # Do not trust install_model's return value alone: check the same
    # install_status the old model-setup menu printed as "(Installed)".
    _, installable = model_manager.get_all_model_details()
    status = next(
        (d["install_status"] for d in installable if d["id"] == model_id), None
    )
    if status != "installed":
        print(f"{model_id} reported success but is not installed", file=sys.stderr)
        return False
    print(f"Installed {model_id}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Self-check of the openvino-ai-plugins-gimp snap runtime. "
        "Does not install models for GIMP or verify GIMP integration.",
    )
    # Hidden from --help: for the Checkbox provider only (see comment above).
    parser.add_argument(
        "--install-model", choices=CHECKBOX_TEST_MODELS, help=argparse.SUPPRESS
    )
    args = parser.parse_args()

    print(GIMP_NOTICE)
    try:
        print_devices()
        if args.install_model and not install_model(args.install_model):
            return 1
    except Exception:
        traceback.print_exc()
        return 1
    print("Self-check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
