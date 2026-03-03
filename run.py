from app import create_app

application = create_app()

if __name__ == "__main__":
    # Run locally for development/demo
    application.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )