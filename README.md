# Vehicle Document Verification (Django edition)

A simplified, non-ML-training version of the YOLOv4 + Tesseract system:
plate detection uses OpenCV's pretrained Haar Cascade classifier instead
of a trained YOLO model, and Tesseract OCR is used exactly as before.

## 1. Install system dependencies

You need the Tesseract OCR engine installed separately from the Python
package (pytesseract is just a wrapper around it):

- **Windows**: download the installer from
  https://github.com/UB-Mannheim/tesseract/wiki, then set
  `TESSERACT_CMD` in `vehicle_verification/settings.py` to the install
  path, e.g. `r"C:\Program Files\Tesseract-OCR\tesseract.exe"`.
- **Mac**: `brew install tesseract`
- **Linux**: `sudo apt install tesseract-ocr`

## 2. Get the Haar Cascade file

Download `haarcascade_russian_plate_number.xml` from OpenCV's GitHub repo:
https://github.com/opencv/opencv/tree/master/data/haarcascades
and place it in `verification/haarcascade_russian_plate_number.xml`
(the path referenced in `settings.HAAR_CASCADE_PATH`).

Despite the name, this cascade works reasonably well on plates from
other countries for a school-project demo -- it's trained on general
plate shapes/edges, not Russian text specifically. For better accuracy
on Nigerian plates specifically, you could later swap in a different
pretrained cascade or contour-based detection.

## 3. Install Python dependencies

```bash
python -m venv venv
source venv/bin/activate   # venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## 4. Set up the database

```bash
python manage.py migrate
python manage.py createsuperuser   # for the admin panel
python manage.py load_dummy_data   # seeds 3 sample vehicle records
```

## 5. Run it

```bash
python manage.py runserver
```

- Upload page: `http://127.0.0.1:8000/`
- Admin panel (view/edit dummy records): `http://127.0.0.1:8000/admin/`

## How it works

1. You upload a vehicle/plate image on the homepage.
2. `verification/utils.py` runs the Haar Cascade over the image to find
   the plate region, crops it, and runs Tesseract OCR on the crop.
3. The cleaned plate text is looked up against `VehicleRecord` entries
   in the database.
4. License/registration expiry dates are compared against today's date
   to determine the verification status.
5. The result (plate text, status, matched owner info, processing time)
   is saved as a `VerificationLog` and shown on the result page.

## Notes for the project

- This uses classical computer vision (Haar Cascade) rather than a
  trained deep learning detector like YOLOv4 -- worth mentioning as a
  deliberate scope/time tradeoff if your report compares to the
  original design.
- OCR accuracy will vary more than the original project's 79.3% figure
  depending on image quality, angle, and lighting -- test with several
  images and note the accuracy you actually observe.
- To extend this toward the original design, you could later add: a
  live webcam capture view (via `django-webcam` or a JS `getUserMedia`
  page that posts frames to the upload endpoint), or swap the Haar
  Cascade for a pretrained YOLO plate-detection model without training
  it yourself.

# vehicle-verification-system
A simplified, non-ML-training version of the YOLOv4 + Tesseract system: plate detection uses OpenCV's pretrained Haar Cascade classifier instead of a trained YOLO model, and Tesseract OCR is used exactly as before.
