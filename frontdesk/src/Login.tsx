import { useState, useEffect } from "react";
import { apiLogin } from "./api";
import './Login.css';

type Props = {
  onLogin: (token: string) => void;
};

const PHONE_IMAGES = [
  "/images/phone1.png",
  "/images/phone2.png",
  "/images/phone3.png",
  "/images/phone4.png",
  "/images/phone5.png",
];

export default function Login({ onLogin }: Props) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      setMousePos({ x: e.clientX, y: e.clientY });
    };
    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, []);

  async function handleLogin() {
    if (!username || !password) {
      alert("Enter username and password");
      return;
    }
    setLoading(true);
    try {
      const res = await apiLogin(username, password);
      onLogin(res.access_token);
    } catch (err) {
      console.error("Login failed:", err);
      alert("Login failed. Check credentials.");
    } finally {
      setLoading(false);
    }
  }

  const floatingPhones = Array.from({ length: 8 }, (_, i) => {
    const src = PHONE_IMAGES[Math.floor(Math.random() * PHONE_IMAGES.length)];
    const angle = Math.random() * 360;
    const radius = 120 + Math.random() * 60;
    const speed = 20 + Math.random() * 20;
    const rotate = Math.random() * 360;
    const scale = 0.6 + Math.random() * 0.8;
    return { id: i, src, angle, radius, speed, rotate, scale };
  });

  return (
    <div className="login-page">
      <div className="login-card-wrapper">
        {floatingPhones.map(phone => {
          const rad = (phone.angle * Math.PI) / 180;
          const offsetX = Math.cos(rad) * phone.radius + (mousePos.x / window.innerWidth - 0.5) * 30;
          const offsetY = Math.sin(rad) * phone.radius + (mousePos.y / window.innerHeight - 0.5) * 30;

          return (
            <img
              key={phone.id}
              src={phone.src}
              className="phone-img interactive"
              style={{
                transform: `translate(${offsetX}px, ${offsetY}px) rotate(${phone.rotate}deg) scale(${phone.scale})`,
                animationDuration: `${phone.speed}s`,
              }}
            />
          );
        })}

        <div className="login-card">
          <h1>🔐 Front Desk Login</h1>
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="input"
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="input"
          />
          <button className="btn login" onClick={handleLogin} disabled={loading}>
            {loading ? "Logging in..." : "Login"}
          </button>
        </div>
      </div>
    </div>
  );
}
