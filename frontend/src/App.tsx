export default function App() {
  // Dynamically uses the host computer's LAN IP (or localhost) so any device
  // on your Wi-Fi opening http://<your-computer-ip>:5173 streams from port 8000
  const videoStreamUrl = `http://${window.location.hostname}:8000/video`;

  return (
    <div style={{ padding: "16px", fontFamily: "sans-serif" }}>
      <h2>Local Video Streaming POC</h2>
      <p>
        Stream endpoint: <code>{videoStreamUrl}</code>
      </p>

      {/* The HTML5 <video> element automatically sends HTTP "Range: bytes=..." headers */}
      <video
        src={videoStreamUrl}
        controls
        style={{ width: "100%", maxWidth: "900px", backgroundColor: "#000" }}
      />
    </div>
  );
}
