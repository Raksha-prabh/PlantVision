import { useState } from "react";
import { AuthContext } from "./auth-context";

export function AuthProvider({ children }) {
  const [token, setToken] = useState(localStorage.getItem("jv_token") || null);
  const [user, setUser] = useState(() => {
    const storedUser = localStorage.getItem("jv_user");
    return storedUser ? JSON.parse(storedUser) : null;
  });

  function login(newToken, newUser) {
    localStorage.setItem("jv_token", newToken);
    localStorage.setItem("jv_user", JSON.stringify(newUser));
    setToken(newToken);
    setUser(newUser);
  }

  function logout() {
    localStorage.removeItem("jv_token");
    localStorage.removeItem("jv_user");
    setToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ token, user, login, logout, isLoggedIn: !!token }}>
      {children}
    </AuthContext.Provider>
  );
}
