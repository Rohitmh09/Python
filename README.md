# FastAPI Student Demo

This project includes a FastAPI service and a Streamlit UI for managing students. The Streamlit UI uses the HTTP API; it does not edit `student.json` directly.

## Run the application

From the `fastAPI_demo` project directory, sync the project environment:

```powershell
uv sync
```

Start FastAPI in one terminal:

```powershell
uv run uvicorn fastapi_demo.main:app --app-dir src --reload
```

Start Streamlit in a second terminal:

```powershell
uv run python -m streamlit run src\fastapi_demo\streamlit_app.py
```

The UI defaults to `http://127.0.0.1:8000`. Keep the API running while using the UI, or change the FastAPI base URL in the sidebar. FastAPI's interactive docs are available at `http://127.0.0.1:8000/docs`.

For browser clients that call FastAPI directly, CORS permits the local origins `http://localhost:8501` and `http://127.0.0.1:8501`. Update `allow_origins` in `main.py` to match your frontend's exact origin when it runs on another host or port. The current Streamlit app sends requests from its Python server, so those requests do not rely on CORS.

## CRUD features

- **Create:** submits a student to `POST /student`.
- **Read:** lists students from `GET /student` and fetches a selected student with `GET /student/{id}`.
- **Update:** edits all fields with `PUT /updatestudent/{id}` or changes the email with `PATCH /updateStudentEmail/{id}`.
- **Delete:** removes the selected student with `DELETE /student/{id}`.

The DELETE endpoint stores changes in the same `student.json` file as the other API operations. The UI displays API validation and connection errors.