import { useState } from "react";
import UploadPanel from "./UploadPanel";
import ChatPanel from "./ChatPanel";
import "./App.css";

export default function App() {
  const [documents, setDocuments] = useState([]);

  function handleUploaded(result) {
    setDocuments((prev) => [...prev, result]);
  }

  return (
    <div className="app">
      <header className="app__header">
        <h1>Dokumentensuche</h1>
        <p>Lade ein PDF hoch und stell Fragen dazu.</p>
      </header>

      <main className="app__grid">
        <UploadPanel documents={documents} onUploaded={handleUploaded} />
        <ChatPanel hasDocuments={documents.length > 0} />
      </main>
    </div>
  );
}
