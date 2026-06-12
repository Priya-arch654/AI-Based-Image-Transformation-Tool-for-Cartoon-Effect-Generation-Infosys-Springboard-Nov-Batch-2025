# AI-Based Image Transformation Tool for Cartoon Effect Generation

This project is a Flask-based web application that lets users upload an image and transform it into different artistic styles such as pencil sketch, cartoon, oil painting, and watercolor.

## Features

- Upload images through a simple web interface
- Apply multiple artistic filters
- Save generated outputs to the user gallery
- User authentication and profile flow
- Subscription-based usage limit for free users

## Tech Stack

- Python
- Flask
- OpenCV
- HTML/CSS/JavaScript
- Jinja2 Templates

## Project Structure

- `main.py` – Flask app and route definitions
- `templates/` – HTML pages for the web UI
- `static/` – CSS, images, uploads, and gallery assets
- `filters/` – Image transformation filter implementations
- `models/` – Model artifacts used for image processing

## Setup Instructions

1. Clone the repository
2. Create and activate a virtual environment
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:

   ```bash
   python main.py
   ```

5. Open your browser and visit:

   ```text
   http://127.0.0.1:5000/
   ```

## Notes

- The project includes basic user sessions and a simple gallery feature.
- Some image processing features depend on OpenCV and available model files in the repository.

## License

This project is intended for educational and demonstration purposes.
