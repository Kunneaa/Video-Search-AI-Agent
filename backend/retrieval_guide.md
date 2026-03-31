1. Build embeddings:

```bash
python embedding_model_2.py
```

2. Build the FAISS index:

```bash
python -c "from app.db.vector_db import build_and_save_indexes_v2; build_and_save_indexes_v2('data/embeddings_v2','data/faiss_index_v2')"
```

3. Run text-to-frame retrieval:

```bash
python scripts/search_text_frame.py "warning sign about landslide risk shown on HTV9 HD at 06:31:31 with a ticker at the bottom" --use-llm --embeddings-root data/embeddings_v2 --index-dir data/faiss_index_v2
```

## Frontend Integration Notes

1. To preview YouTube videos for retrieved frames, make sure the `data/media_info` directory exists and contains the metadata links.

2. Run the services in separate terminals:

- Terminal 1: `cd backend && uvicorn app.main:app --reload`
- Terminal 2: `cd frontend && npm install && npm run dev`

3. In the retrieval section:

- Enter an English query if the LLM service is disabled.
- Adjust the optional controls as needed and run the search.
- Click an image to open the image preview modal if keyframes are available.
- Click `Preview Frame` to open the video preview modal if `media_info` is available.
