# Smart File Organizer

This is a comprehensive file organization application with modular architecture.

## Project Structure

- `src/smart_file_organizer/`: Main package with core modules
  - `core/`: Core functionality
  - `watcher/`: File watching capabilities
  - `classifier/`: File classification logic
  - `organizer/`: File organization engine
  - `ui/`: User interface components
  - `scheduler/`: Scheduling and automation
  - `database/`: Data storage and management
  - `utils/`: Utility functions and helpers

- `tests/`: Test suite with unit, integration, and fixture directories
- `models/`: Pre-trained models and training data
- `resources/`: Icons, translations, and default configurations
- `scripts/`: Build, installer, and signing scripts for all platforms
- `docs/`: Documentation files
- `config/`: Configuration files

## Getting Started

To run the application:
1. Install dependencies: `pip install -r requirements.txt`
2. Configure the application: `cp config/default.json config/local.json`
3. Run the application: `python src/smart_file_organizer/main.py`

For development, see the documentation in the `docs/` directory.