# FamilyStuff

A simple blog application built with Flask, using JSON for data storage.

## Features

- Password-protected blog viewing
- Admin panel for managing posts
- Support for unlimited photos and videos per post
- No database required, all data stored in JSON

## Setup

1. Ensure Python 3.8+ is installed.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the app: `python app.py`

The app will run on `http://127.0.0.1:5000/`

## Usage

### Viewing the Blog

- Go to the root URL and enter the viewer password: `viewpass`

### Admin Access

- Go to `/admin_login`
- Username: `admin`
- Password: `adminpass`

### Managing Posts

- Add new posts with title, body, and media files
- Edit existing posts (add more media)
- Delete posts (removes associated media files)

## Security Notes

- Change the secret key in `app.py`
- Update the hardcoded passwords and hashes
- For production, use a proper WSGI server like Gunicorn

## Deployment

### Environment Variables

Copy `.env.example` to `.env` and update the values:

```bash
cp .env.example .env
# Edit .env with your production values
```

### Option 1: Heroku

1. Install Heroku CLI
2. Create a Heroku app: `heroku create your-app-name`
3. Set environment variables:
   ```bash
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set ADMIN_USER=your-admin-user
   heroku config:set ADMIN_PASSWORD=your-admin-password
   heroku config:set VIEWER_PASSWORD=your-viewer-password
   ```
4. Deploy: `git push heroku main`

### Option 2: Railway

1. Connect your GitHub repo to Railway
2. Set environment variables in Railway dashboard
3. Deploy automatically

### Option 3: Render

1. Connect your GitHub repo to Render
2. Use the provided `render.yaml` configuration
3. Set environment variables in Render dashboard
4. Deploy

### Option 4: Docker

1. Build the image: `docker build -t familyblog .`
2. Run the container: `docker run -p 8000:8000 -e SECRET_KEY=your-key familyblog`

### Option 5: VPS/Cloud Server

1. Upload your code to the server
2. Install dependencies: `pip install -r requirements.txt`
3. Set environment variables
4. Run with Gunicorn: `gunicorn --bind 0.0.0.0:8000 app:app`
5. Set up Nginx as a reverse proxy (recommended)

## File Structure

- `app.py`: Main Flask application
- `templates/`: HTML templates
- `static/`: CSS and JS files
- `data/posts.json`: JSON storage for posts
- `uploads/`: Uploaded media files
