# AI Interior CAD Generator 🏗️

A beautiful Streamlit-based web application that automatically generates 2D AutoCAD floor plans (`.dxf`) from architectural requirements. 

This project integrates directly with a local **LM Studio** language model (like Gemma) to understand design constraints and translates them into a strict JSON architecture, which is then dynamically plotted into a multi-layered AutoCAD DXF file.

## 🚀 Features
- **Interactive UI**: A professional Streamlit dashboard layout.
- **LLM Powered**: Leverages local LM Studio instances to parse architectural requirements into a highly constrained 2D layout schema.
- **AutoCAD Generation**: Outputs `.dxf` format that can be easily loaded into AutoCAD, LibreCAD, or any standard CAD viewer. Includes specific styling layers for walls, rooms, doors, windows, text, and furniture.
- **Robust Fallback**: Comes with a deterministic layout engine `template_builder.py` that guarantees a generated house plan even if the language model output fails validation or times out.
- **Quick Workflow**: Designed to quickly mock up 2D floor plans on the fly without heavy lifting.

## 🛠️ Architecture
- `app.py`: Streamlit User Interface.
- `prompts.py`: Dynamic JSON schema enforcement and prompt engineering for LM Studio.
- `lm_client.py`: API integration layer for local LLMs via the `openai` Python package.
- `validator.py`: Ensures outputs adhere to plot boundaries, dimensions, and necessary root keys.
- `template_builder.py`: Fallback geometry generator mapping constraints deterministically.
- `cad_generator.py`: Powered by `ezdxf`, performs the geometry plotting and creates CAD layers.

## 💻 Installation

1. Ensure you have Python installed.
2. Clone this repository and navigate to the project directory:
   ```bash
   git clone https://github.com/Swarup215/AutoCad.git
   cd AutoCad/ai-cad-generator
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Running Locally
1. Start your **LM Studio** local server on port `1234` (`http://localhost:1234/v1`).
2. Make sure you have loaded a capable instruction model (like Gemma).
3. Run the Streamlit interface:
   ```bash
   streamlit run app.py
   ```
4. Access the web app via your browser at `http://localhost:8501`. Review the placeholder requirements and hit **Generate CAD** to download your JSON and DXF outputs!
