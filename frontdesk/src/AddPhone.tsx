import { useState } from "react";
import { apiPost } from "./api";
import './PhoneItem.css';

type Props = {
  token: string;
  onAdded: () => void;
};

export default function AddPhone({ token, onAdded }: Props) {
  const [brand, setBrand] = useState("");
  const [model, setModel] = useState("");
  const [condition, setCondition] = useState("NEW");
  const [price, setPrice] = useState(0);

  async function handleAdd() {
    if (!brand || !model) {
      alert("Please enter brand and model.");
      return;
    }

    const body = { brand, model_name: model, condition, base_price: Number(price) };

    try {
      await apiPost("/phones", body, token);
      setBrand(""); setModel(""); setCondition("NEW"); setPrice(0);
      onAdded();
    } catch (err) {
      console.error("❌ Add phone failed:", err);
      alert("Failed to add phone. Check console.");
    }
  }

  return (
    <div className="add-phone-card">
      <h3>➕ Add New Phone</h3>
      <input placeholder="Brand" value={brand} onChange={(e) => setBrand(e.target.value)} className="input" />
      <input placeholder="Model Name" value={model} onChange={(e) => setModel(e.target.value)} className="input" />
      <select value={condition} onChange={(e) => setCondition(e.target.value)} className="input">
        <option value="NEW">NEW</option>
        <option value="AS_NEW">AS_NEW</option>
        <option value="GOOD">GOOD</option>
        <option value="SCRAP">SCRAP</option>
      </select>
      <input type="number" placeholder="Price" value={price} onChange={(e) => setPrice(Number(e.target.value))} className="input" />
      <button className="btn save" onClick={handleAdd}>Add Phone</button>
    </div>
  );
}
