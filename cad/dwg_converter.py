import os
import platform
import shutil
import subprocess


def find_oda_converter():
    """Auto-detect ODA File Converter installation path."""
    # Check system PATH first
    path = shutil.which("ODAFileConverter")
    if path:
        return path

    # Common installation locations by OS
    if platform.system() == "Windows":
        candidates = [
            r"C:\Program Files\ODA\ODAFileConverter\ODAFileConverter.exe",
            r"C:\Program Files (x86)\ODA\ODAFileConverter\ODAFileConverter.exe",
            r"C:\Program Files\ODA\ODAFileConverter 25.4.0\ODAFileConverter.exe",
            r"C:\Program Files\ODA\ODAFileConverter 24.12.0\ODAFileConverter.exe",
        ]
    elif platform.system() == "Darwin":
        candidates = [
            "/Applications/ODAFileConverter.app/Contents/MacOS/ODAFileConverter",
        ]
    else:
        candidates = [
            "/usr/bin/ODAFileConverter",
            "/usr/local/bin/ODAFileConverter",
            "/opt/ODA/ODAFileConverter/ODAFileConverter",
        ]

    for c in candidates:
        if os.path.exists(c):
            return c

    return None


def convert_dxf_to_dwg(dxf_path: str, output_dir: str = "outputs") -> tuple:
    """
    Convert a .dxf file to .dwg using ODA File Converter CLI.

    ODA CLI signature:
    ODAFileConverter <input_dir> <output_dir> <input_format> <output_format> <recurse> <audit> [filter]

    Returns: (dwg_path, error_message)
    """
    oda_path = find_oda_converter()

    if not oda_path:
        return None, (
            "ODA File Converter not found. "
            "Download free from: https://www.opendesign.com/guestfiles/oda_file_converter "
            "Install it, then restart the app."
        )

    if not os.path.exists(dxf_path):
        return None, f"DXF file not found: {dxf_path}"

    input_dir = os.path.dirname(os.path.abspath(dxf_path))
    output_dir = os.path.abspath(output_dir)
    os.makedirs(output_dir, exist_ok=True)

    cmd = [
        oda_path,
        input_dir,    # input folder
        output_dir,   # output folder
        "ACAD2018",   # input format
        "ACAD2018",   # output format (DWG)
        "0",          # recurse: no
        "1",          # audit: yes
        "*.dxf"       # filter
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

        base_name = os.path.splitext(os.path.basename(dxf_path))[0]
        dwg_path = os.path.join(output_dir, base_name + ".dwg")

        if os.path.exists(dwg_path):
            return dwg_path, None
        else:
            stderr = result.stderr.strip() or "Unknown error — DWG file not created"
            return None, f"ODA conversion failed: {stderr}"

    except subprocess.TimeoutExpired:
        return None, "ODA conversion timed out after 60 seconds."
    except Exception as e:
        return None, f"Conversion error: {str(e)}"
