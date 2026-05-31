import { useState } from "react";
import axios from "axios";

function UploadForm() {
  
  const [purchaseFile, setPurchaseFile] = useState(null);
  const [itaxFile, setItaxFile] = useState(null);

  const [purchaseColumns, setPurchaseColumns] = useState([]);
  const [itaxColumns, setItaxColumns] = useState([]);

  const [purchaseIdCol, setPurchaseIdCol] = useState("");
  const [purchaseAmtCol, setPurchaseAmtCol] = useState("");

  const [itaxIdCol, setItaxIdCol] = useState("");
  const [itaxAmtCol, setItaxAmtCol] = useState("");

  const [result, setResult] = useState(null);
  const [downloadUrl, setDownloadUrl] = useState(null);

  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(false);

  const [schemaFile, setSchemaFile] = useState(null);  // ✅ ADD HERE

  // ✅ FIXED URL
  const BASE_URL = "https://turbo-telegram-r4jw5q4xj7v2x59r-8000.app.github.dev";

  const fetchColumns = async (file, setColumns) => {
    const formData = new FormData();
    formData.append("file", file);

    const res = await axios.post(`${BASE_URL}/get-columns/`, formData);
    setColumns(res.data.columns);
  };

  const handleSubmit = async () => {
    console.log("RUN CLICKED ✅");

    if (!purchaseFile || !itaxFile) {
      alert("Upload both files bro 😤");
      return;
    }

    if (!purchaseIdCol || !purchaseAmtCol || !itaxIdCol || !itaxAmtCol) {
      alert("Select all columns bro 😤");
      return;
    }

    const formData = new FormData();

    formData.append("purchase_file", purchaseFile);
    formData.append("itax_file", itaxFile);

    formData.append("purchase_id_col", purchaseIdCol);
    formData.append("purchase_amt_col", purchaseAmtCol);

    formData.append("itax_id_col", itaxIdCol);
    formData.append("itax_amt_col", itaxAmtCol);

    if (schemaFile) {
  formData.append("schema_file", schemaFile);
  }

    setLoading(true);

    try {
      const res = await axios.post(`${BASE_URL}/reconcile/`, formData);

      setResult(res.data.data);
      setDownloadUrl(`${BASE_URL}${res.data.download_url}`);
    } catch (err) {
      console.error(err);
      alert("Backend error bro 😤");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>LedgerLinkAI 🔥</h2>

     <h3>Purchase Register</h3>
       <input
         type="file"
           onChange={(e) => {
           const file = e.target.files[0];
            setPurchaseFile(file);
          fetchColumns(file, setPurchaseColumns);
         }}
       />

           {purchaseColumns.length > 0 && (
        <>
          <select
            onChange={(e) => setPurchaseIdCol(e.target.value)}
            style={{ display: "block", marginBottom: "10px" }}
          >
            <option>Select ID column</option>
            {purchaseColumns.map((col) => (
              <option key={col}>{col}</option>
            ))}
          </select>

          <select
            onChange={(e) => setPurchaseAmtCol(e.target.value)}
            style={{ display: "block", marginBottom: "10px" }}
          >
            <option>Select Amount column</option>
            {purchaseColumns.map((col) => (
              <option key={col}>{col}</option>
            ))}
          </select>
        </>
      )}

      <h3>iTax File</h3>
      <input
        type="file"
        onChange={(e) => {
          const file = e.target.files[0];
          setItaxFile(file);
          fetchColumns(file, setItaxColumns);
        }}
      />

      {itaxColumns.length > 0 && (
        <>
          <select onChange={(e) => setItaxIdCol(e.target.value)}>
            <option>Select ID column</option>
            {itaxColumns.map((col) => (
              <option key={col}>{col}</option>
            ))}
          </select>

          <select onChange={(e) => setItaxAmtCol(e.target.value)}>
            <option>Select Amount column</option>
            {itaxColumns.map((col) => (
              <option key={col}>{col}</option>
            ))}
          </select>
        </>
      )}
       
       <h3>Schema Template (Optional)</h3>
         <input
            type="file"
            onChange={(e) => setSchemaFile(e.target.files[0])}
          />

      <button onClick={handleSubmit}>Run Reconciliation</button>

      {loading && <p>🔄 Running reconciliation...</p>}

      {result && (
        <div style={{ display: "flex", gap: "20px", marginTop: "20px" }}>
          <div>✅ Matched: {result.filter(r => r.status === "MATCHED").length}</div>
          <div>❌ Missing: {result.filter(r => r.status?.includes("MISSING")).length}</div>
          <div>⚠ Extra: {result.filter(r => r.status === "EXTRA_IN_ITAX").length}</div>
        </div>
      )}

      {/* ✅ TABLE */}
      {result && (
        <table border="1" style={{ marginTop: "20px", width: "100%" }}>
          <thead>
            <tr>
              <th>ID</th>
              <th>VAT A</th>
              <th>VAT B</th>
              <th>Status</th>
              <th>Value Check</th>
              <th>Difference</th>
            </tr>
          </thead>

          <tbody>
            {result
              .filter((row) =>
                row.id?.toLowerCase().includes(search.toLowerCase())
              )
              .map((row, index) => (
                <tr key={index}>
                  <td>{row.id}</td>
                  <td>{row.vat_a}</td>
                  <td>{row.vat_b}</td>
                  <td>{row.status}</td>
                  <td>{row.value_check}</td>
                  <td>{row.difference}</td>
                </tr>
              ))}
          </tbody>
        </table>
      )}

      {downloadUrl && (
        <div style={{ marginTop: "20px" }}>
          <a href={downloadUrl}>
            <button>⬇ Download Excel Report</button>
          </a>
        </div>
      )}
    </div>
  );
}

export default UploadForm;



