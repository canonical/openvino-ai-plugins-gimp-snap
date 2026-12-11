# Checkbox Provider for OpenVINO AI Plugins for GIMP Snap

This directory contains the Checkbox Provider for the OpenVINO AI Plugins for GIMP snap, including the snap recipe for building the snap and integrating with the Checkbox snap. The test plan runs the `openvino-ai-plugins-gimp.self-check` command to verify the snap's runtime (Python stack, OpenVINO devices, first-run setup and a small test model install). These tests run inside the `openvino-ai-plugins-gimp` snap only; they do not verify that GIMP is correctly integrated with the snap.

## Installation

Prerequisites:

```
sudo snap install --classic snapcraft
sudo snap install checkbox24
sudo snap install lxd
sudo adduser ubuntu lxd
lxd init --auto
```

Now build and install the sample content consumer snap and the checkbox provider for OpenVINO AI Plugins for GIMP:

```
git clone https://github.com/canonical/openvino-ai-plugins-gimp-snap.git

# build and install the checkbox tests for openvino-ai-plugins-gimp
cd openvino-ai-plugins-gimp-snap/checkbox
snapcraft
sudo snap install --dangerous --classic ./checkbox-openvino-ai-plugins-gimp_1.0.0_amd64.snap
```

## Installing test dependencies

```
checkbox-openvino-ai-plugins-gimp.install-full-deps
```

By default, `checkbox-openvino-ai-plugins-gimp.install-full-deps` will NOT install the `openvino-ai-plugins-gimp` snap. This is by design as typically tests will be run on a modified version of the snap built and installed locally. To install the latest version from the `latest/stable` channel in the Snap Store use:

```
checkbox-openvino-ai-plugins-gimp.install-full-deps --install_from_store
```

Note that the checkbox tests write the config file and models to the `openvino-ai-plugins-gimp` snap's own user data directory (`~/snap/openvino-ai-plugins-gimp/common`), which is the only place `openvino-ai-plugins-gimp.self-check` can write. GIMP does not read from this directory, so these files are only used by the tests. The tests check that this config file and these models are created, so they must not exist before a run. Between checkbox runs, you can remove these files and directories by passing the `--clean_plugin_dirs` option:

```
checkbox-openvino-ai-plugins-gimp.install-full-deps --clean_plugin_dirs
```

**IMPORTANT**: please use this with caution as it will remove models that you may have previously installed to a machine for running the OpenVINO AI plugins with GIMP.

## Automated run

Both launchers run non-root jobs as the user who starts them (`[agent] normal_user` is set to `$(id -un)` by `bin/launcher-wrapper`), so run them as the user whose device access you want to test.

```
checkbox-openvino-ai-plugins-gimp.test-runner-automated
```

## Manual run

```
checkbox-openvino-ai-plugins-gimp.test-runner
```
