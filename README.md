# Django Faces

A Django web app that protects children's privacy in photos: it detects the faces of
minors with **AWS Rekognition** and blurs them before the picture is shared.

## How it works

1. Upload a photo from the home page.
2. Open it from the gallery. The app sends it to AWS Rekognition, which returns every
   face with an estimated age range.
3. Faces whose estimated age may be under 18 are marked on the image. You can adjust
   the marked areas or add new ones by hand (Jcrop).
4. Click **Blur**: Pillow blurs those areas and saves a new copy. The original is kept
   untouched.

## Tech stack

- **Backend:** Python, Django 4.2 (LTS), SQLite
- **Computer vision:** AWS Rekognition through `boto3`
- **Image processing:** Pillow
- **Frontend:** HTML, CSS, JavaScript (Fetch API, Jcrop)

## Run it locally

```bash
git clone https://github.com/aitorTD/django_faces.git
cd django_faces
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env          # then fill in your values
cd django_aitor
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000>.

### Configuration

Settings are read from a `.env` file in the repository root (see `.env.example`):

| Variable | What it does |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key. Optional in development: a temporary one is generated if it is missing. |
| `DJANGO_DEBUG` | `1` for development, `0` for production. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated list of allowed hosts. |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | Credentials of an AWS account with access to Rekognition. |
| `AWS_REGION` | AWS region for Rekognition (default `us-west-2`). |

Without AWS credentials the app still runs: no faces are detected automatically, but
you can select areas by hand and blur them.

## Tests

```bash
cd django_aitor
python manage.py test
```

The tests cover uploading, the gallery, blurring (the original must stay untouched),
filtering minors' faces and the behaviour when AWS is not available. Rekognition is
mocked, so no AWS account is needed to run them.

## Background

Built in early 2023 during my specialisation course in Artificial Intelligence and
Big Data. It was originally developed with an AWS student account, which is no longer
active, so a valid AWS account is needed for the automatic detection.

## Possible improvements

- User accounts, so each user only sees their own photos
- Batch processing of several images at once
- Other privacy filters (pixelation, solid boxes)
