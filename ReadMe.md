<p align="center">
  <img src="labsarb-Liff/assets/logo.png" alt="Labsarb logo" width="160">
</p>

# Labsarb

**Lab Submission and Verification System**: a serverless web app on AWS that checks screenshots of students' lab work automatically.

An instructor uploads one example of the correct result. When a student submits a screenshot, the system reads the text in the image, compares it with the example, and saves a pass or fail result with a score.

Team project for CS232 (cloud computing), Thammasat University, March–May 2026. Placed 1st in the course-wide final presentation.

## Features

**Students**
- Log in with a Thammasat University account (TU API)
- See open labs, descriptions and submission history
- Upload a screenshot with a preview before submitting
- View the score, status and a log that lists matched and missing words

**Instructors and TAs**
- Create a lab with a description, deadline and example image
- See pass, fail and pending counts for each lab
- Review each submission with its image, score and log
- Add students by ID, looked up through the TU API

## Architecture

```mermaid
flowchart LR
    U[Web app<br/>HTML, CSS, JavaScript] --> G[API Gateway]
    G --> A[Lambda: tu-auth<br/>Python]
    G --> D[Lambda: data-api<br/>Node.js]
    A --> T[TU API]
    A --> DB[(DynamoDB)]
    D --> DB
    D -. presigned URL .-> U
    U -->|upload image| S[(S3)]
    S -->|example image| P[Lambda: template_save<br/>Python]
    S -->|student image| C[Lambda: reko_checkproject<br/>Python]
    P --> X[Textract and Rekognition]
    C --> X
    P --> DB
    C --> DB
```

| Service | Used for |
|---|---|
| API Gateway | Routes requests from the web app to Lambda |
| Lambda | Login, data API, example processing and checking |
| S3 | Stores images and triggers the checking functions |
| Textract | Reads the text in each image |
| Rekognition | Detects whether an image contains non-text content, such as a diagram |
| DynamoDB | Stores users, lab templates and results |

## How checking works

1. The instructor's example image is uploaded to S3. `template_save.py` extracts its unique words and records whether it contains a picture.
2. The student uploads a screenshot named `studentId_firstName_labId`, for example `6700000000_Somchai_Lab1.png`.
3. `reko_checkproject.py` checks that the student exists and that the name in the file matches the database.
4. Textract reads the image. The student's name must appear on a line containing `=`, such as `name = Somchai`. Otherwise the submission is rejected.
5. The score is the share of the example's words found in the student's image:

   `score = matched words / words in the example × 100`

6. If the example contains a picture, the submission must contain one too.
7. A score of 85% or higher passes. The result and log are saved to DynamoDB.

## Project structure

```
labsarb-Liff/         Web app: login page, student/ and ta/ pages
labsarb-tu-auth/      Login and student lookup through the TU API (Python)
labsarb-data-api/     REST API for students, labs, submissions and uploads (Node.js)
labsarb-ai-engine/    Example processing and submission checking (Python)
API_DOCUMENT.md       Early API contract agreed by the team
```

`labsarb-ai-engine/*.mjs` are early mock-ups. The checking logic is in the two Python files. The folder name `labsarb-Liff` comes from the first design, which used LINE LIFF before the team moved to a web app.

## API

| Method | Path | Description |
|---|---|---|
| GET | `/students` | List students |
| POST | `/students` | Add a student |
| GET | `/students/{id}` | Get one student's results |
| DELETE | `/students/{id}` | Remove a student |
| GET | `/labs` | List labs |
| GET | `/submissions` | List results, with optional `student_id` and `lab_id` filters |
| POST | `/upload-url` | Get a presigned S3 upload URL (valid for 60 seconds) |
| POST | `/edit-lab` | Create or update a lab or submission |
| POST | `/update-score` | Update a score |
| DELETE | `/delete` | Delete a submission |

Login is a separate endpoint handled by `labsarb-tu-auth`.

## Running your own copy

The project was deployed by hand in the AWS console, so there is no deployment script.

1. Create three DynamoDB tables:

   | Table | Partition key | Sort key |
   |---|---|---|
   | `Labsarb_Users` | `student_id` | – |
   | `LabsarbTemplates` | `lab_id` | – |
   | `LabsarbResults` | `student_id` | `lab_id` |

2. Create an S3 bucket, allow `PUT` from the web app's origin in its CORS settings, and set `BUCKET` in `labsarb-data-api/index.mjs`.
3. Create the four Lambda functions and give them access to the services they use. Set `TU_APPLICATION_KEY` as an environment variable on the login function.
4. Add S3 triggers: `teacher_template/` to `template_save` and `student_assignment/submissions/` to `reko_checkproject`.
5. Connect the login and data API functions to API Gateway.
6. Replace the API URLs in `login.html`, `student/student-portal.js`, `ta/ta-portal.js` and `ta/ta-students-logic.js`.
7. Serve `labsarb-Liff/` as a static site and open `login.html`.

## Known limitations

This is a course prototype and is not ready for production use.

- TA login is a mock, and the data API does not check who is calling it.
- Checking compares words only. It does not consider their order, layout or meaning.
- Lab IDs should not contain spaces or underscores, because the ID is read from the file name.

