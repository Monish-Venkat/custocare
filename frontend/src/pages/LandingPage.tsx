import { Box, Button, Grid, Paper, Typography } from "@mui/material";
import { Link } from "react-router-dom";

export default function LandingPage() {
  return (
    <Grid container spacing={4} alignItems="center">
      <Grid item xs={12} md={6}>
        <Typography variant="h3" fontWeight={700} mb={2}>
          Unified Service Command Center
        </Typography>
        <Typography variant="h6" color="text.secondary" mb={3}>
          Capture issues from mail and the web. Route them instantly to the right service
          group using an on-device Ollama model that gradually swaps to your own ML classifier.
        </Typography>
        <Box display="flex" gap={2}>
          <Button component={Link} to="/register-owner" size="large" variant="contained">
            Get Started
          </Button>
          <Button component={Link} to="/customer" size="large" variant="outlined">
            Submit a Ticket
          </Button>
        </Box>
      </Grid>
      <Grid item xs={12} md={6}>
        <Paper elevation={3} sx={{ p: 3 }}>
          <Typography variant="subtitle1" fontWeight={600} mb={2}>
            Live Classification Preview
          </Typography>
          <Typography variant="body2" color="text.secondary">
            • Owner adds service groups<br />
            • Employees log in with company code<br />
            • Customers type or email issues<br />
            • Ollama classifies and stores training data<br />
            • Switch to in-house ML when dataset matures
          </Typography>
        </Paper>
      </Grid>
    </Grid>
  );
}

