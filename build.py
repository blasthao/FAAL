# -*- coding: utf-8 -*-
"""
Windows 打包脚本 - 家庭资产配置实验室 V7
=========================================
推荐：使用独立、精简的 Conda 环境打包，避免 diabetes/totalseg 等医学AI环境中的
PyTorch、SciPy、TensorFlow、IPython 等无关依赖被 PyInstaller 扫描。

推荐流程（Anaconda Prompt）：
    conda create -n familyasset python=3.10 -y
    conda activate familyasset
    cd /d "D:\\software developed\\invest"
    python -m pip install -r requirements.txt
    python build.py

输出：
    dist/FamilyAssetPlanner/FamilyAssetPlanner.exe
    dist/FamilyAssetPlanner/_internal/...
    dist/FamilyAssetPlanner/启动家庭资产配置实验室.bat
    dist/FamilyAssetPlanner/运行说明.txt
    FamilyAssetPlanner_Windows.zip

注意：请整体交付 FamilyAssetPlanner 文件夹或 ZIP，不要只复制 EXE。
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import sys
import traceback
from pathlib import Path

APP_NAME = "FamilyAssetPlanner"
APP_TITLE = "家庭资产配置实验室"

PREFERRED_APP_FILES = [
    "family_asset_planner_v7.py",
    "family_asset_planner.py",
    "family_asset_planner_v6_1.py",
]

BASE_DIR = Path(__file__).resolve().parent
BUILD_ROOT = BASE_DIR / "build" / APP_NAME
WORK_DIR = BUILD_ROOT / "work"
SPEC_DIR = BUILD_ROOT / "spec"
DIST_ROOT = BASE_DIR / "dist"
APP_DIST_DIR = DIST_ROOT / APP_NAME

EXCLUDED_MODULES = [
    "torch", "torchvision", "torchaudio", "tensorboard",
    "tensorflow", "tensorflow_core", "keras",
    "scipy", "sklearn", "scikit_learn",
    "matplotlib", "IPython", "ipykernel", "jupyter",
    "pytest", "pytest_cov", "nose",
    "cv2", "opencv", "monai",
    "numba", "llvmlite", "sympy",
]

HIDDEN_IMPORTS = [
    "streamlit.web.cli",
    "streamlit.runtime",
    "streamlit.runtime.scriptrunner",
    "numpy",
    "pandas",
    "plotly",
    "plotly.graph_objects",
    "pyarrow",
]


def print_step(message: str) -> None:
    print(f"\n{'=' * 72}\n{message}\n{'=' * 72}")


def find_app_script() -> Path:
    for name in PREFERRED_APP_FILES:
        candidate = BASE_DIR / name
        if candidate.is_file():
            return candidate

    candidates = sorted(
        p for p in BASE_DIR.glob("family_asset_planner*.py")
        if p.is_file()
        and p.name.lower() not in {"build.py", "_streamlit_launcher.py"}
    )
    if len(candidates) == 1:
        return candidates[0]
    if len(candidates) > 1:
        names = "\n".join(f"  - {p.name}" for p in candidates)
        raise RuntimeError(
            "发现多个主程序文件，无法可靠判断版本：\n"
            f"{names}\n"
            "请将本次要打包的程序命名为 family_asset_planner_v7.py。"
        )
    raise FileNotFoundError(
        "找不到主程序。请将 family_asset_planner_v7.py、build.py 放在同一目录。"
    )


def check_environment() -> None:
    if os.name != "nt":
        raise RuntimeError("此脚本用于在 Windows 本机打包 Windows EXE，请在 Windows 运行。")

    required = ["streamlit", "numpy", "pandas", "plotly", "pyarrow"]
    missing = [name for name in required if importlib.util.find_spec(name) is None]
    if missing:
        raise RuntimeError(
            "当前环境缺少以下依赖："
            + ", ".join(missing)
            + "\n请执行：python -m pip install -r requirements.txt"
        )

    if importlib.util.find_spec("PyInstaller") is None:
        raise RuntimeError(
            "当前环境未安装 PyInstaller。\n"
            "请执行：python -m pip install --upgrade pyinstaller"
        )

    print(f"Python：{sys.version.split()[0]}")
    print(f"解释器：{sys.executable}")
    print(f"递归限制（调整前）：{sys.getrecursionlimit()}")


def write_launcher(app_filename: str) -> Path:
    BUILD_ROOT.mkdir(parents=True, exist_ok=True)
    launcher_path = BUILD_ROOT / "_streamlit_launcher.py"

    launcher_template = r"""# -*- coding: utf-8 -*-
# PyInstaller entry point for the Streamlit application.
import os
import sys
from pathlib import Path

APP_FILENAME = __APP_FILENAME__


def resource_path(filename):
    bundle_root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return bundle_root / filename


def main():
    app_path = resource_path(APP_FILENAME)
    if not app_path.is_file():
        raise FileNotFoundError("Cannot find bundled Streamlit app: " + str(app_path))

    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    os.environ["STREAMLIT_GLOBAL_DEVELOPMENT_MODE"] = "false"
    os.environ["STREAMLIT_SERVER_HEADLESS"] = "false"
    os.chdir(str(app_path.parent))

    from streamlit.web import cli as stcli

    sys.argv = [
        "streamlit",
        "run",
        str(app_path),
        "--server.address=127.0.0.1",
        "--server.port=8501",
        "--server.headless=false",
        "--global.developmentMode=false",
        "--browser.gatherUsageStats=false",
    ]
    stcli.main()


if __name__ == "__main__":
    main()
"""
    launcher_template = launcher_template.replace("__APP_FILENAME__", repr(app_filename))
    launcher_path.write_text(launcher_template, encoding="utf-8")
    return launcher_path


def build_args(launcher_path: Path, app_script: Path) -> list[str]:
    data_separator = ";" if os.name == "nt" else ":"
    args = [
        "--noconfirm",
        "--clean",
        "--onedir",
        "--console",
        "--name", APP_NAME,
        "--distpath", str(DIST_ROOT),
        "--workpath", str(WORK_DIR),
        "--specpath", str(SPEC_DIR),
        "--contents-directory", "_internal",
        "--log-level", "INFO",
        "--add-data", f"{app_script}{data_separator}.",
    ]

    # Streamlit requires bundled frontend/static resources.
    args.extend(["--collect-all", "streamlit"])
    # Plotly includes package assets used by charts.
    args.extend(["--collect-all", "plotly"])
    args.extend(["--collect-all", "pyarrow"])

    for module in HIDDEN_IMPORTS:
        args.extend(["--hidden-import", module])

    for module in EXCLUDED_MODULES:
        args.extend(["--exclude-module", module])

    for package in ["streamlit", "numpy", "pandas", "plotly", "pyarrow"]:
        if importlib.util.find_spec(package) is not None:
            args.extend(["--copy-metadata", package])

    args.append(str(launcher_path))
    return args


def write_distribution_files() -> None:
    bat_path = APP_DIST_DIR / "启动家庭资产配置实验室.bat"
    bat_path.write_text(
        '@echo off\r\n'
        'chcp 65001 >nul\r\n'
        'cd /d "%~dp0"\r\n'
        'echo 正在启动家庭资产配置实验室...\r\n'
        'FamilyAssetPlanner.exe\r\n'
        'if errorlevel 1 (\r\n'
        '  echo.\r\n'
        '  echo 程序启动失败，请保留此窗口中的报错信息。\r\n'
        '  pause\r\n'
        ')\r\n',
        encoding="utf-8"
    )

    readme_path = APP_DIST_DIR / "运行说明.txt"
    readme_path.write_text(
        f"""{APP_TITLE} - Windows 运行说明
=====================================

1. 启动方式
双击“启动家庭资产配置实验室.bat”，或运行 FamilyAssetPlanner.exe。

2. 本地访问地址
http://127.0.0.1:8501

3. 关闭程序
关闭启动时出现的控制台窗口，即可停止本地服务。
仅关闭浏览器网页不会保证后台服务退出。

4. 发布与复制
请复制整个 FamilyAssetPlanner 文件夹，包括 _internal 文件夹。
不要只复制 FamilyAssetPlanner.exe。

5. 端口占用
如提示端口 8501 被占用，请先关闭之前启动的本软件或其他占用8501端口的程序。

6. 安全软件提示
Windows Defender 或其他安全软件可能对自制 EXE 显示提示。
请确认文件来自可信的开发者和打包流程后再决定是否放行。

7. 软件用途
本软件仅用于个人家庭资产配置与长期收益情景模拟，不构成投资、法律、税务或外汇业务建议。
收益率和汇率均为假设；ETF投资不保本。
""",
        encoding="utf-8"
    )


def main() -> int:
    print_step("家庭资产配置实验室 V7 - Windows 打包工具")
    try:
        check_environment()
        app_script = find_app_script()
        print(f"主程序：{app_script.name}")

        # Increase recursion before importing PyInstaller, as recommended by
        # the PyInstaller RecursionError diagnostic.
        new_limit = max(5000, sys.getrecursionlimit() * 5)
        sys.setrecursionlimit(new_limit)
        print(f"递归限制（调整后）：{sys.getrecursionlimit()}")

        BUILD_ROOT.mkdir(parents=True, exist_ok=True)
        DIST_ROOT.mkdir(parents=True, exist_ok=True)

        if APP_DIST_DIR.exists():
            shutil.rmtree(APP_DIST_DIR)
        if WORK_DIR.exists():
            shutil.rmtree(WORK_DIR)
        if SPEC_DIR.exists():
            shutil.rmtree(SPEC_DIR)
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        SPEC_DIR.mkdir(parents=True, exist_ok=True)

        launcher_path = write_launcher(app_script.name)
        args = build_args(launcher_path, app_script)

        print_step("开始 PyInstaller 分析与打包")
        print("通过 PyInstaller Python API 运行，并在同一进程内提高递归限制。")
        print("已排除本软件不使用的 PyTorch、TensorFlow、SciPy、IPython、pytest 等可选模块。")

        import PyInstaller.__main__
        PyInstaller.__main__.run(args)

        exe_path = APP_DIST_DIR / f"{APP_NAME}.exe"
        if not APP_DIST_DIR.exists() or not exe_path.exists():
            raise RuntimeError("PyInstaller 未生成预期 EXE，请检查上方日志。")

        write_distribution_files()

        zip_base = BASE_DIR / f"{APP_NAME}_Windows"
        zip_path = shutil.make_archive(
            str(zip_base),
            "zip",
            root_dir=str(DIST_ROOT),
            base_dir=APP_NAME,
        )

        print_step("打包完成")
        print(f"程序目录：{APP_DIST_DIR}")
        print(f"EXE 文件：{exe_path}")
        print(f"ZIP 压缩包：{zip_path}")
        print("发布时请整体复制程序文件夹或 ZIP。")
        return 0

    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else 1
        print_step(f"PyInstaller 退出，代码：{code}")
        return code
    except Exception as exc:
        print_step("打包失败")
        print(f"{type(exc).__name__}: {exc}")
        traceback.print_exc()
        print("\n建议：优先按说明建立全新的 familyasset Conda 环境后重新打包。")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
