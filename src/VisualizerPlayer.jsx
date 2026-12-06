
import { useEffect, useRef, useState } from "react";
import "./VisualizerPlayer.css";

export default function VisualizerPlayer({ song }) {
  const audioRef = useRef(null);
  const canvasRef = useRef(null);
  const audioContextRef = useRef(null);
  const analyserRef = useRef(null);
  const animationRef = useRef(null);

  const [isPlaying, setIsPlaying] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    audio.pause();
    audio.currentTime = 0;
    setIsPlaying(false);
    setError("");

    if (animationRef.current) {
      cancelAnimationFrame(animationRef.current);
    }
  }, [song?.id, song?.audioUrl]);

  useEffect(() => {
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }

      if (audioContextRef.current) {
        audioContextRef.current.close();
      }
    };
  }, []);

  function setupAudioAnalyser() {
    const audio = audioRef.current;

    if (!audio || !window.AudioContext) {
      setError("Your browser does not support the audio visualizer.");
      return null;
    }

    if (!audioContextRef.current) {
      const context = new window.AudioContext();
      const analyser = context.createAnalyser();

      analyser.fftSize = 128;
      analyser.smoothingTimeConstant = 0.82;

      const source = context.createMediaElementSource(audio);
      source.connect(analyser);
      analyser.connect(context.destination);

      audioContextRef.current = context;
      analyserRef.current = analyser;
    }

    return audioContextRef.current;
  }

  function drawVisualizer() {
    const canvas = canvasRef.current;
    const analyser = analyserRef.current;

    if (!canvas || !analyser) return;

    const context = canvas.getContext("2d");
    const bufferLength = analyser.frequencyBinCount;
    const data = new Uint8Array(bufferLength);

    function draw() {
      animationRef.current = requestAnimationFrame(draw);

      analyser.getByteFrequencyData(data);

      const width = canvas.clientWidth;
      const height = canvas.clientHeight;
      const pixelRatio = window.devicePixelRatio || 1;

      if (
        canvas.width !== Math.floor(width * pixelRatio) ||
        canvas.height !== Math.floor(height * pixelRatio)
      ) {
        canvas.width = Math.floor(width * pixelRatio);
        canvas.height = Math.floor(height * pixelRatio);
      }

      context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
      context.clearRect(0, 0, width, height);

      const barsCount = 42;
      const gap = 5;
      const barWidth = (width - gap * (barsCount - 1)) / barsCount;

      for (let i = 0; i < barsCount; i++) {
        const value = data[i] || 0;
        const barHeight = Math.max(5, (value / 255) * height * 0.85);
        const x = i * (barWidth + gap);
        const y = (height - barHeight) / 2;

        const gradient = context.createLinearGradient(0, y, 0, y + barHeight);
        gradient.addColorStop(0, "#e1c7ff");
        gradient.addColorStop(1, "#8b63e6");

        context.fillStyle = gradient;
        context.beginPath();
        context.roundRect(x, y, barWidth, barHeight, 6);
        context.fill();
      }
    }

    if (animationRef.current) {
      cancelAnimationFrame(animationRef.current);
    }

    draw();
  }

  async function handlePlayPause() {
    const audio = audioRef.current;

    if (!audio || !song?.audioUrl) {
      setError("This song does not have an audio URL.");
      return;
    }

    setError("");

    try {
      if (audio.paused) {
        const audioContext = setupAudioAnalyser();
        if (!audioContext) return;

        if (audioContext.state === "suspended") {
          await audioContext.resume();
        }

        await audio.play();
        setIsPlaying(true);
        drawVisualizer();
      } else {
        audio.pause();
        setIsPlaying(false);

        if (animationRef.current) {
          cancelAnimationFrame(animationRef.current);
        }
      }
    } catch {
      setError("Unable to play this song. Check the audio URL.");
      setIsPlaying(false);
    }
  }

  function handleEnded() {
    setIsPlaying(false);

    if (animationRef.current) {
      cancelAnimationFrame(animationRef.current);
    }
  }

  if (!song) {
    return (
      <section className="visualizer-player empty-player">
        Select a song to start the player.
      </section>
    );
  }

  return (
    <section className="visualizer-player">
      <audio
        ref={audioRef}
        src={song.audioUrl || undefined}
        crossOrigin="anonymous"
        onEnded={handleEnded}
        onPause={() => setIsPlaying(false)}
      />

      <div className="player-heading">
        <div>
          <p className="player-label">NOW PLAYING</p>
          <h3>{song.title}</h3>
          <p className="player-artist">{song.artist}</p>
        </div>

        <button
          className="play-button"
          onClick={handlePlayPause}
          aria-label={isPlaying ? "Pause song" : "Play song"}
        >
          {isPlaying ? "Ⅱ" : "▶"}
        </button>
      </div>

      <canvas
        ref={canvasRef}
        className="visualizer-canvas"
        aria-label="Audio visualizer"
      />

      {error && <p className="player-error">{error}</p>}
    </section>
  );
}
