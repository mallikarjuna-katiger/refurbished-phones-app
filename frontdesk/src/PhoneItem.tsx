import { useState } from "react";
import { apiPatch, apiDelete } from "./api";

type Props = {
  phone: any;
  token: string;
  onUpdated: () => void;
};

export default function PhoneItem({ phone, token, onUpdated }: Props) {
  const [isEditing, setIsEditing] = useState(false);
  const [brand, setBrand] = useState(phone.brand);
  const [model, setModel] = useState(phone.model_name);
  const [condition, setCondition] = useState(phone.condition);
  const [price, setPrice] = useState(phone.base_price);

  async function handleSave() {
    try {
      const body = { brand, model_name: model, condition, base_price: Number(price) };
      await apiPatch(`/phones/${phone.id}`, body, token);
      setIsEditing(false);
      onUpdated();
    } catch (err) {
      console.error("Update failed:", err);
      alert("Update failed. Check console for details.");
    }
  }

  async function handleDelete() {
    if (!confirm(`Delete ${phone.brand} ${phone.model_name}?`)) return;
    try {
      await apiDelete(`/phones/${phone.id}`, token);
      onUpdated();
    } catch (err) {
      console.error("Delete failed:", err);
    }
  }

  return (
    <div className={`phone-card ${isEditing ? "editing" : ""}`}>
      {phone.image && <img src={phone.image} alt={phone.model_name} className="phone-image" />}
      <div className="details">
        {isEditing ? (
          <>
            <input value={brand} onChange={(e) => setBrand(e.target.value)} />
            <input value={model} onChange={(e) => setModel(e.target.value)} />
            <select value={condition} onChange={(e) => setCondition(e.target.value)}>
              <option value="NEW">NEW</option>
              <option value="AS_NEW">AS_NEW</option>
              <option value="GOOD">GOOD</option>
              <option value="SCRAP">SCRAP</option>
            </select>
            <input type="number" value={price} onChange={(e) => setPrice(Number(e.target.value))} />
          </>
        ) : (
          <>
            <strong>{phone.brand}</strong>
            <span>{phone.model_name}</span>
            <span className="badge">{phone.condition}</span>
            <span className="price">₹{phone.base_price}</span>
          </>
        )}
      </div>
      <div className="actions">
        {isEditing ? (
          <>
            <button className="btn save" onClick={handleSave}>💾 Save</button>
            <button className="btn cancel" onClick={() => setIsEditing(false)}>❌ Cancel</button>
          </>
        ) : (
          <>
            <button className="btn edit" onClick={() => setIsEditing(true)}>✏️ Edit</button>
            <button className="btn delete" onClick={handleDelete}>🗑 Delete</button>
          </>
        )}
      </div>
    </div>
  );
}
