from website import create_app

app = create_app()

if __name__ == "__main__":
    import socket
    try:
        # Create a dummy socket to connect to an external IP (doesn't actually connect) to get the local IP used for routing
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = "127.0.0.1"
        
    print(f"Server is running on: http://{local_ip}:5000")
    app.run(debug=True, host='0.0.0.0')
