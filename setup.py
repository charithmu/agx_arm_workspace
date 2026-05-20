from glob import glob
import os

from setuptools import find_packages, setup

package_name = "agx_arm_workspace"


def _collect_data_files():
    data_files = [
        (
            "share/ament_index/resource_index/packages",
            [f"resource/{package_name}"],
        ),
        (f"share/{package_name}", ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.py")),
    ]

    for root_dir in ("urdf", "config"):
        if not os.path.isdir(root_dir):
            continue
        for dirpath, _dirnames, filenames in os.walk(root_dir):
            install_files = [os.path.join(dirpath, filename) for filename in filenames]
            if install_files:
                data_files.append(
                    (os.path.join("share", package_name, dirpath), install_files)
                )

    return data_files


setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=_collect_data_files(),
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Charith Munasinghe",
    maintainer_email="mung@zhaw.ch",
    description="Workspace-level robot description package for Piper Studio.",
    license="Apache-2.0",
)