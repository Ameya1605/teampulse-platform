import React, { useEffect, useState, ChangeEvent } from "react";
import { Upload, File, Download, Trash } from "lucide-react";

interface Document {
  id: number;
  filePath: string;
  sizeBytes: number;
}

const formatSize = (bytes: number) => {
  if (bytes < 1024) return `${bytes} B`;
  const kb = bytes / 1024;
  if (kb < 1024) return `${kb.toFixed(1)} KB`;
  const mb = kb / 1024;
  if (mb < 1024) return `${mb.toFixed(1)} MB`;
  const gb = mb / 1024;
  return `${gb.toFixed(1)} GB`;
};

const DocumentStorage: React.FC = () => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [uploading, setUploading] = useState<boolean>(false);

  const fetchDocuments = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch("/document-storage");
      if (!res.ok) throw new Error(`Error ${res.status}`);
      const data: Document[] = await res.json();
      setDocuments(data);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const uploadDocument = async (file: File) => {
    setUploading(true);
    setError(null);
    try {
      const form = new FormData();
      form.append("file", file);
      const res = await fetch("/document-storage", {
        method: "POST",
        body: form,
      });
      if (!res.ok) throw new Error(`Upload failed ${res.status}`);
      const newDoc: Document = await res.json();
      setDocuments((prev) => [...prev, newDoc]);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setUploading(false);
    }
  };

  const deleteDocument = async (id: number) => {
    if (!window.confirm("Delete this document?")) return;
    setError(null);
    try {
      const res = await fetch(`/document-storage/${id}`, {
        method: "DELETE",
      });
      if (!res.ok) throw new Error(`Delete failed ${res.status}`);
      setDocuments((prev) => prev.filter((d) => d.id !== id));
    } catch (e) {
      setError((e as Error).message);
    }
  };

  const downloadDocument = async (id: number, fileName: string) => {
    setError(null);
    try {
      const res = await fetch(`/document-storage/${id}/download`);
      if (!res.ok) throw new Error(`Download failed ${res.status}`);
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = fileName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (e) {
      setError((e as Error).message);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    uploadDocument(files[0]);
    e.target.value = "";
  };

  return (
    <div className="max-w-4xl mx-auto p-6 bg-white rounded-xl shadow-sm border border-zinc-200">
      <h2 className="text-2xl font-semibold text-zinc-900 mb-4">Document Storage</h2>

      <div className="flex items-center space-x-2 mb-6">
        <label
          htmlFor="file-upload"
          className="inline-flex items-center px-4 py-2 bg-zinc-800 text-white rounded-xl cursor-pointer hover:bg-zinc-700 transition-colors"
        >
          <Upload className="h-5 w-5 mr-2" />
          <span>Upload Document</span>
        </label>
        <input
          id="file-upload"
          type="file"
          className="hidden"
          onChange={handleFileChange}
          disabled={uploading}
        />
        {uploading && (
          <span className="text-sm text-zinc-500">Uploading...</span>
        )}
      </div>

      {loading ? (
        <div className="text-center text-zinc-500">Loading documents...</div>
      ) : error ? (
        <div className="text-center text-red-600">{error}</div>
      ) : documents.length === 0 ? (
        <div className="text-center text-zinc-500">No documents found.</div>
      ) : (
        <ul className="space-y-3">
          {documents.map((doc) => {
            const fileName = doc.filePath.split("/").pop() ?? "Unnamed";
            return (
              <li
                key={doc.id}
                className="flex items-center justify-between p-4 bg-zinc-50 rounded-xl border border-zinc-200"
              >
                <div className="flex items-center space-x-3">
                  <File className="h-6 w-6 text-zinc-500" />
                  <div>
                    <p className="font-medium text-zinc-800">{fileName}</p>
                    <p className="text-sm text-zinc-500">
                      {formatSize(doc.sizeBytes)}
                    </p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => downloadDocument(doc.id, fileName)}
                    className="p-2 rounded-full hover:bg-zinc-200 transition-colors"
                    title="Download"
                  >
                    <Download className="h-5 w-5 text-zinc-700" />
                  </button>
                  <button
                    onClick={() => deleteDocument(doc.id)}
                    className="p-2 rounded-full hover:bg-red-100 transition-colors"
                    title="Delete"
                  >
                    <Trash className="h-5 w-5 text-red-600" />
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
};

export default DocumentStorage;