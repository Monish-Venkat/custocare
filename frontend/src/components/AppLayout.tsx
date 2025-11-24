import { AppBar, Box, Button, Container, Toolbar, Typography } from "@mui/material";
import { Link, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function AppLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <Box minHeight="100vh" bgcolor="#f5f7fa">
      <AppBar position="static" color="transparent" elevation={0} sx={{ borderBottom: "1px solid #e5e7eb" }}>
        <Toolbar sx={{ display: "flex", gap: 3 }}>
          <Typography variant="h6" component={Link} to="/" sx={{ textDecoration: "none", color: "primary.main" }}>
            CustTcare
          </Typography>
          <Button component={Link} to="/customer">
            Customer Portal
          </Button>
          <Button component={Link} to="/login">
            Login
          </Button>
          <Button component={Link} to="/register-owner">
            Owner Sign-up
          </Button>
          <Button component={Link} to="/register-employee">
            Employee Sign-up
          </Button>
          {user && (
            <>
              <Button component={Link} to="/dashboard">
                Dashboard
              </Button>
              <Button component={Link} to="/training-data">
                Training Data
              </Button>
              <Button onClick={handleLogout} color="error">
                Logout
              </Button>
            </>
          )}
        </Toolbar>
      </AppBar>
      <Container maxWidth="lg" sx={{ py: 6 }}>
        <Outlet />
      </Container>
    </Box>
  );
}

