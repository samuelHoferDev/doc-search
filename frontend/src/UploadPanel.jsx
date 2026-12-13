import { useRef, useState } from "react";
import { uploadDocument } from "./api";

export default function UploadPanel({ documents, onUploaded }) {
  const [status, setStatus] = useState("idle"); // idle | uploading | error
  const [errorMessage, setErrorMessage] = useState("");
  const inputRef = useRef(null);

  async function handleFiles(fileList) {
    const file = fileList?.[0];
    if (!file) return;

    setStatus("uploading");
    setErrorMessage("");
    try {
      const result = await uploadDocument(file);
      onUploaded(result);
      setStatus("idle");
    } catch {
      setStatus("error");
      setErrorMessage(
        "Hochladen fehlgeschlagen. Prüfe, ob das Backend läuft und die Datei ein PDF ist."
      );
    } finally {
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  return (
    <section className="panel">
      <h2>Dokumente</h2>

      <label
        className={`dropzone ${status === "uploading" ? "dropzone--busy" : ""}`}
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          handleFiles(e.dataTransfer.files);
        }}
      >
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf"
          onChange={(e) => handleFiles(e.target.files)}
          hidden
        />
        <span className="dropzone__title">
          {status === "uploading" ? "Wird verarbeitet …" : "PDF hier ablegen"}
        </span>
        <span className="dropzone__hint">oder klicken, um eine Datei zu wählen</span>
      </label>

      {status === "error" && <p className="error-text">{errorMessage}</p>}

      <ul className="doc-list">
        {documents.length === 0 && (
          <li className="doc-list__empty">Noch keine Dokumente hochgeladen.</li>
        )}
        {documents.map((doc, i) => (
          <li key={i} className="doc-list__item">
            <span className="doc-list__name">{doc.filename}</span>
            <span className="doc-list__meta">{doc.chunks} Abschnitte</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
