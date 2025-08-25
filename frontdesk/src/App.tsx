import { useState, useEffect } from "react";
import Login from "./Login";
import PhoneItem from "./PhoneItem";
import { apiGet, apiPost } from "./api";
import './App.css';

type Phone = {
  id: number;
  brand: string;
  model_name: string;
  condition: string;
  base_price: number;
  image?: string; // optional image url
};

export default function App() {
  const [token, setToken] = useState<string | null>(null);
  const [phones, setPhones] = useState<Phone[]>([]);
  const [newBrand, setNewBrand] = useState("");
  const [newModel, setNewModel] = useState("");
  const [newCondition, setNewCondition] = useState("NEW");
  const [newPrice, setNewPrice] = useState<number>(0);
  const [loading, setLoading] = useState(false);

  const fetchPhones = async () => {
    if (!token) return;
    try {
      const data = await apiGet("/phones", token);
      setPhones(data);
    } catch (err) {
      console.error("Failed to fetch phones:", err);
    }
  };

  useEffect(() => {
    fetchPhones();
  }, [token]);

  const handleAddPhone = async () => {
    if (!newBrand || !newModel || !newPrice) {
      alert("Fill all fields");
      return;
    }
    setLoading(true);
    try {
      await apiPost(
        "/phones",
        {
          brand: newBrand,
          model_name: newModel,
          condition: newCondition,
          base_price: Number(newPrice),
        },
        token
      );
      setNewBrand("");
      setNewModel("");
      setNewPrice(0);
      setNewCondition("NEW");
      fetchPhones();
    } catch (err) {
      console.error("Add phone failed:", err);
      alert("Failed to add phone.");
    } finally {
      setLoading(false);
    }
  };

  if (!token) return <Login onLogin={(t) => setToken(t)} />;

  return (
    <div className="main-page">
      <h1 className="page-title">📱 Available Phones</h1>

      <div className="phones-grid">
        {/* Add New Phone Card */}
        <div className="add-phone-card">
          <input
            type="text"
            placeholder="Brand"
            value={newBrand}
            onChange={(e) => setNewBrand(e.target.value)}
          />
          <input
            type="text"
            placeholder="Model Name"
            value={newModel}
            onChange={(e) => setNewModel(e.target.value)}
          />
          <select
            value={newCondition}
            onChange={(e) => setNewCondition(e.target.value)}
          >
            <option value="NEW">NEW</option>
            <option value="AS_NEW">AS_NEW</option>
            <option value="GOOD">GOOD</option>
            <option value="SCRAP">SCRAP</option>
          </select>
          <input
            type="number"
            placeholder="Base Price"
            value={newPrice}
            onChange={(e) => setNewPrice(Number(e.target.value))}
          />
          <button className="btn add" onClick={handleAddPhone} disabled={loading}>
            {loading ? "Adding..." : "➕ Add Phone"}
          </button>
        </div>

        {/* Phone Items */}
        {phones.map((phone) => (
          <PhoneItem
            key={phone.id}
            phone={phone}
            token={token}
            onUpdated={fetchPhones}
          />
        ))}
      </div>
    </div>
  );
}
