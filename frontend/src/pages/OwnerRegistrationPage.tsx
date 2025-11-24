import { useState } from "react";
import { Alert, Box, Button, IconButton, Paper, Stack, TextField, Typography } from "@mui/material";
import DeleteIcon from "@mui/icons-material/Delete";

import { AuthAPI } from "../api/endpoints";

type Group = { name: string; description?: string };

export default function OwnerRegistrationPage() {
  const [form, setForm] = useState({
    companyName: "",
    ownerName: "",
    email: "",
    password: ""
  });
  const [groups, setGroups] = useState<Group[]>([{ name: "", description: "" }]);
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const updateGroup = (idx: number, key: keyof Group, value: string) => {
    setGroups((prev) => prev.map((group, i) => (i === idx ? { ...group, [key]: value } : group)));
  };

  const addGroup = () => setGroups((prev) => [...prev, { name: "", description: "" }]);
  const removeGroup = (idx: number) => setGroups((prev) => prev.filter((_, i) => i !== idx));

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setSuccess(null);
    setError(null);
    try {
      const { data } = await AuthAPI.registerOwner({ ...form, serviceGroups: groups });
      setSuccess(`Company created! Share this code with your team: ${data.companyCode}`);
      setForm({ companyName: "", ownerName: "", email: "", password: "" });
      setGroups([{ name: "", description: "" }]);
    } catch (err: any) {
      setError(err.response?.data?.message || "Unable to register");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper sx={{ maxWidth: 640, mx: "auto", p: 4 }}>
      <Typography variant="h5" mb={3}>
        Owner Onboarding
      </Typography>
      {success && <Alert severity="success">{success}</Alert>}
      {error && <Alert severity="error">{error}</Alert>}
      <Box component="form" onSubmit={handleSubmit}>
        <Stack spacing={2}>
          <TextField label="Company name" value={form.companyName} onChange={(e) => setForm((f) => ({ ...f, companyName: e.target.value }))} required />
          <TextField label="Owner name" value={form.ownerName} onChange={(e) => setForm((f) => ({ ...f, ownerName: e.target.value }))} required />
          <TextField label="Email" value={form.email} onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))} required />
          <TextField
            label="Password"
            type="password"
            value={form.password}
            onChange={(e) => setForm((f) => ({ ...f, password: e.target.value }))}
            required
          />
          <Typography variant="subtitle1">Service groups</Typography>
          {groups.map((group, idx) => (
            <Stack direction="row" spacing={2} alignItems="center" key={idx}>
              <TextField
                label="Group name"
                value={group.name}
                onChange={(e) => updateGroup(idx, "name", e.target.value)}
                required
                fullWidth
              />
              <TextField
                label="Description"
                value={group.description}
                onChange={(e) => updateGroup(idx, "description", e.target.value)}
                fullWidth
              />
              <IconButton onClick={() => removeGroup(idx)} disabled={groups.length === 1}>
                <DeleteIcon />
              </IconButton>
            </Stack>
          ))}
          <Button variant="outlined" onClick={addGroup}>
            Add group
          </Button>
          <Button type="submit" variant="contained" disabled={loading}>
            {loading ? "Creating..." : "Create company"}
          </Button>
        </Stack>
      </Box>
    </Paper>
  );
}

