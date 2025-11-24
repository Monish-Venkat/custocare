import { useEffect, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
  Paper,
  Stack,
  TextField,
  Typography
} from "@mui/material";

import { IssueAPI } from "../api/endpoints";
import { useAuth } from "../context/AuthContext";

type Issue = {
  id: number;
  message: string;
  status: string;
  serviceGroup: string | null;
  confidence: number;
  channel: string;
  createdAt: string;
};

export default function DashboardPage() {
  const [issues, setIssues] = useState<Issue[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [selectedIssue, setSelectedIssue] = useState<Issue | null>(null);
  const [resolutionNotes, setResolutionNotes] = useState("");
  const [success, setSuccess] = useState<string | null>(null);
  const { user } = useAuth();

  const loadIssues = async () => {
    setLoading(true);
    try {
      const { data } = await IssueAPI.list();
      setIssues(data);
    } catch (err: any) {
      setError(err.response?.data?.message || "Unable to load issues");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadIssues();
  }, []);

  const handleResolve = async () => {
    if (!selectedIssue) return;
    try {
      await IssueAPI.resolve(selectedIssue.id, { resolutionNotes });
      setSuccess("Customer notified about resolution.");
      setResolutionNotes("");
      setSelectedIssue(null);
      await loadIssues();
    } catch (err: any) {
      setError(err.response?.data?.message || "Unable to resolve issue");
    }
  };

  return (
    <Box>
      <Typography variant="h4" mb={1}>
        {user?.role === "owner" ? "Company Overview" : "My Service Queue"}
      </Typography>
      <Typography variant="body1" color="text.secondary" mb={3}>
        {user?.role === "owner"
          ? "Monitor every incoming request, see its predicted service group, and drill into training data."
          : "Focus view for your assigned group. Close issues and keep the dataset growing."}
      </Typography>
      {error && <Alert severity="error">{error}</Alert>}
      {success && <Alert severity="success">{success}</Alert>}
      <Grid container spacing={2}>
        {issues.map((issue) => (
          <Grid item xs={12} md={6} key={issue.id}>
            <Paper sx={{ p: 3, display: "flex", flexDirection: "column", gap: 1.5 }}>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Chip label={issue.status} color={issue.status === "resolved" ? "success" : "warning"} />
                <Chip label={issue.channel} variant="outlined" />
              </Stack>
              <Typography variant="subtitle2" color="text.secondary">
                {new Date(issue.createdAt).toLocaleString()}
              </Typography>
              <Typography variant="body1">{issue.message}</Typography>
              <Typography variant="caption" color="text.secondary">
                Predicted group: {issue.serviceGroup || "N/A"} | Confidence: {(issue.confidence * 100).toFixed(0)}%
              </Typography>
              {issue.status !== "resolved" && (
                <Button variant="contained" onClick={() => setSelectedIssue(issue)}>
                  Resolve & notify
                </Button>
              )}
            </Paper>
          </Grid>
        ))}
        {!issues.length && !loading && (
          <Grid item xs={12}>
            <Paper sx={{ p: 4, textAlign: "center" }}>No issues yet.</Paper>
          </Grid>
        )}
      </Grid>

      <Dialog open={!!selectedIssue} onClose={() => setSelectedIssue(null)} maxWidth="sm" fullWidth>
        <DialogTitle>Resolution message</DialogTitle>
        <DialogContent>
          <Typography variant="body2" mb={2}>
            Customer will receive the message below through the same channel.
          </Typography>
          <TextField
            multiline
            rows={4}
            fullWidth
            value={resolutionNotes}
            onChange={(e) => setResolutionNotes(e.target.value)}
            placeholder="Describe what was fixed..."
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSelectedIssue(null)}>Cancel</Button>
          <Button variant="contained" onClick={handleResolve}>
            Notify customer
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

