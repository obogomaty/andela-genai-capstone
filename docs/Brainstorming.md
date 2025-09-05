# Study Notes AI

## Entities

- **users** - email, name, educational_level, ...
- **auth_token** - user_id, ...
- **flashcards** - user_id, course_id, ...
- **courses** - name, educational_level, ...
  ...

## Tasks

### Core

#### 1. Create a production-ready docker image for the backend

#### 2. Create a production-ready docker image for the frontend

#### 3. Create a read-only endpoint that returns the educational levels (hard-code this values) - /v1/educational-levels (id, name)

These values should be hard-coded as they won't be changing frequently

```json
[
  { "id": "xxxx", "name": "Secondary" },
  { "id": "xxxx", "name": "Undergraduate" },
  { "id": "xxxx", "name": "Postgraduate" }
]
```

#### 4. Add an endpoint for creating a course (name, educational_level) -

    - POST /v1/courses
    - PUT /v1/courses
    - GET /v1/courses
    - GET /v1/courses/:id

#### 5. Add PDF document upload functionality

- Add an endpoint for uploading documents for a course - /v1/courses/:id/upload
- This should be temporarily saved on the save??? (is there a value in saving this permanently)
- From the frontend, a user selects a course and uploads a document
- Add filetype validation, e.g. checking file extension, at the frontend

#### 6. Implement authentication feature

- Add the ff endpoints:

  ```POST /v1/auth/login.  (Email)
    POST /v1/auth/verify. (Token,…)
    GET /v1/users/me
    PUT /v1/users/me (email, name, educational_level)
  ```

  NOTE: Perhaps add a `DEMO_MODE` environment variable to let the backend return the token to the frontend that can be used to automatically access the system

- From the frontend, allow a user to login

### LLM Integration

#### 7. Ingest data from (uploaded) documents into a vector storage system

- Add metadata to the documents such as `user_id`, `course_id`, etc. These will be helpful in querying for the data during the retrieval process
- Use chromadb as a vector database
- Use an environment variable such as `INGESTION_MAX_PAGES` to limit the number of pages to be ingested

#### 8. Add an endpoint for generating flashcards from ingested documents

- POST /v1/courses/:id/generate-flashcards
- Craft prompt that can generate flashcards for a course

#### 9. Add an endpoint for retrieving flashcards for a course

- GET /v1/courses/:id/flashcards

#### 10. Add an endpoint for generating quizzes for a course

- POST /v1/courses/:id/generate-quizzes

#### 11. Add an endpoint for chatting with the LLM with the context limited to a course

- POST /v1/courses/:id/chat

### Guardrails

- Are there any relevant we can put into the application. PII - email address, phone
