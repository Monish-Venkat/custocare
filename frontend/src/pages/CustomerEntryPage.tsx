import { useState } from "react";
import { Alert, Box, Button, Paper, Stack, TextField, Typography } from "@mui/material";

import { IssueAPI } from "../api/endpoints";

export default function CustomerEntryPage() {
  const [form, setForm] = useState({
    companyCode: "",
    customerName: "",
    customerContact: "",
    message: ""
  });
  const [result, setResult] = useState<{
    serviceGroup?: string | null;
    confidence?: number;
    explanation?: string;
  } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const { data } = await IssueAPI.classify({
        companyCode: form.companyCode,
        customerName: form.customerName,
        customerContact: form.customerContact,
        message: form.message,
        channel: "web"
      });
      setResult(data);
      setForm((prev) => ({ ...prev, message: "" }));
    } catch (err: any) {
      setError(err.response?.data?.message || "Unable to submit issue");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper sx={{ maxWidth: 640, mx: "auto", p: 4 }}>
      <Typography variant="h5" mb={2}>
        Submit an issue
      </Typography>
      <Typography variant="body2" color="text.secondary" mb={3}>
        Paste the same message you would email. We will route it instantly.
      </Typography>
      {error && <Alert severity="error">{error}</Alert>}
      {result && (
        <Alert severity="success" sx={{ mb: 2 }}>
          Assigned to: {result.serviceGroup || "Manual review"} | Confidence:{" "}
          {result.confidence ? `${Math.round(result.confidence * 100)}%` : "N/A"}
        </Alert>
      )}
      <Box component="form" onSubmit={handleSubmit}>
        <Stack spacing={2}>
          <TextField
            label="Company code"
            value={form.companyCode}
            onChange={(e) => setForm((f) => ({ ...f, companyCode: e.target.value }))}
            required
          />
          <TextField
            label="Your name"
            value={form.customerName}
            onChange={(e) => setForm((f) => ({ ...f, customerName: e.target.value }))}
          />
          <TextField
            label="Email address"
            value={form.customerContact}
            onChange={(e) => setForm((f) => ({ ...f, customerContact: e.target.value }))}
          />
          <TextField
            label="Issue details"
            multiline
            rows={5}
            value={form.message}
            onChange={(e) => setForm((f) => ({ ...f, message: e.target.value }))}
            required
          />
          <Button variant="contained" type="submit" disabled={loading}>
            {loading ? "Routing..." : "Send"}
          </Button>
        </Stack>
      </Box>
    </Paper>
  );
}

