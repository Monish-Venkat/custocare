import { useEffect, useState } from "react";
import { Alert, Box, Paper, Stack, Typography } from "@mui/material";

import { IssueAPI } from "../api/endpoints";

type Sample = {
  id: number;
  message: string;
  label: string | null;
  channel: string;
  createdAt: string;
};

export default function TrainingDataPage() {
  const [samples, setSamples] = useState<Sample[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    IssueAPI.samples()
      .then(({ data }) => setSamples(data))
      .catch((err) => setError(err.response?.data?.message || "Unable to load samples"));
  }, []);

  return (
    <Box>
      <Typography variant="h4" mb={2}>
        Training dataset
      </Typography>
      <Typography variant="body2" color="text.secondary" mb={3}>
        Every classified ticket is stored here so you can audit or export it to train the lightweight ML model that
        eventually replaces Ollama for your org.
      </Typography>
      {error && <Alert severity="error">{error}</Alert>}
      <Stack spacing={2}>
        {samples.map((sample) => (
          <Paper key={sample.id} sx={{ p: 3 }}>
            <Typography variant="subtitle2" color="text.secondary" mb={1}>
              {sample.channel.toUpperCase()} • {new Date(sample.createdAt).toLocaleString()}
            </Typography>
            <Typography variant="body1" mb={1}>
              {sample.message}
            </Typography>
            <Typography variant="caption">Label: {sample.label || "Pending human review"}</Typography>
          </Paper>
        ))}
        {!samples.length && <Paper sx={{ p: 4 }}>No samples yet.</Paper>}
      </Stack>
    </Box>
  );
}

