import { useState } from "react";
import Home from "./pages/Home";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { getToken } from "./api";
import Login from "./pages/login";
import Signup from "./pages/signup";
import History from "./pages/History";

export default function App() {
  function ProtectedRoute({ children }) {
    if (!getToken()) return <Navigate to="/login" replace />;
    return children;
  }
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Home />
            </ProtectedRoute>
          }
        />
        <Route
          path="/history"
          element={
            <ProtectedRoute>
              <History />
            </ProtectedRoute>
          }
        />

        <Route
          path="*"
          element={<Navigate to={getToken() ? "/" : "/login"} replace />}
        />
      </Routes>
    </BrowserRouter>
  );
}
