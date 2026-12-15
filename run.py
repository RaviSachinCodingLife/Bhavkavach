import threading, webbrowser, uvicorn
if __name__ == "__main__":
    threading.Timer(3, lambda: webbrowser.open("http://127.0.0.1:8000")).start()
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000)
