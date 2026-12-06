
import { useState } from "react";
import VisualizerPlayer from "./VisualizerPlayer";

export default function App() {
  const songs = [
    {
      id: "1",
      title: "Dreams",
      artist: "Demo Artist",
      mood: "Calm",
      energy: 25,
      image: "https://placehold.co/160x160",
      audioUrl: "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    },
    {
      id: "2",
      title: "Adventure",
      artist: "Demo Artist",
      mood: "Energetic",
      energy: 85,
      image: "https://placehold.co/160x160",
      audioUrl: "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3",
    },
  ];

  const [selectedSong, setSelectedSong] = useState(songs[0]);

  return (
    <main style={{
      maxWidth: "700px",
      margin: "50px auto",
      padding: "20px",
      color: "white",
      background: "#171821",
      minHeight: "80vh",
      borderRadius: "20px"
    }}>
      <h1>Music Player</h1>

      <h2>Select a song</h2>

      {songs.map((song) => (
        <button
          key={song.id}
          onClick={() => setSelectedSong(song)}
          style={{
            margin: "5px",
            padding: "12px",
            cursor: "pointer"
          }}
        >
          {song.title}
        </button>
      ))}

      {selectedSong && (
        <>
          <aside>
            <h3>{selectedSong.title}</h3>
            <p>{selectedSong.artist}</p>
            <p>Mood: {selectedSong.mood}</p>
            <p>Energy: {selectedSong.energy}%</p>
          </aside>

          <VisualizerPlayer song={selectedSong} />
        </>
      )}
    </main>
  );
}
