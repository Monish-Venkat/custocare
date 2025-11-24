import { Route, Routes } from "react-router-dom";
import { CssBaseline, ThemeProvider, createTheme } from "@mui/material";

import LoginPage from "./pages/LoginPage";
import OwnerRegistrationPage from "./pages/OwnerRegistrationPage";
import EmployeeRegistrationPage from "./pages/EmployeeRegistrationPage";
import DashboardPage from "./pages/DashboardPage";
import CustomerEntryPage from "./pages/CustomerEntryPage";
import TrainingDataPage from "./pages/TrainingDataPage";
import LandingPage from "./pages/LandingPage";
import AppLayout from "./components/AppLayout";
import ProtectedRoute from "./components/ProtectedRoute";

const theme = createTheme({
  palette: {
    primary: {
      main: "#0B6E4F"
    },
    secondary: {
      main: "#3FB98C"
    }
  },
  shape: {
    borderRadius: 12
  }
});

export default function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<LandingPage />} />
          <Route path="/customer" element={<CustomerEntryPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register-owner" element={<OwnerRegistrationPage />} />
          <Route path="/register-employee" element={<EmployeeRegistrationPage />} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <DashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/training-data"
            element={
              <ProtectedRoute>
                <TrainingDataPage />
              </ProtectedRoute>
            }
          />
        </Route>
      </Routes>
    </ThemeProvider>
  );
}

