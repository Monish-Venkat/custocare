import { useEffect, useState } from "react";
import {
  Alert,
  Box,
  Button,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  TextField,
  Typography
} from "@mui/material";

import { AuthAPI, CompanyAPI } from "../api/endpoints";

type Group = { id: number; name: string };

export default function EmployeeRegistrationPage() {
  const [companyCode, setCompanyCode] = useState("");
  const [groups, setGroups] = useState<Group[]>([]);
  const [selectedGroup, setSelectedGroup] = useState<number | "">("");
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [loadingGroups, setLoadingGroups] = useState(false);

  useEffect(() => {
    const fetchGroups = async () => {
      if (!companyCode || companyCode.length < 3) {
        setGroups([]);
        setSelectedGroup("");
        setError(null);
        return;
      }
      setLoadingGroups(true);
      setError(null);
      try {
        const { data } = await CompanyAPI.publicServiceGroups(companyCode);
        setGroups(data || []);
        setSelectedGroup(""); // Reset selection when groups change
        if (data && data.length > 0) {
          setError(null);
        } else {
          setError("No service groups found for this company code");
        }
      } catch (err: any) {
        setGroups([]);
        setSelectedGroup("");
        setError(err.response?.data?.message || "Invalid company code");
      } finally {
        setLoadingGroups(false);
      }
    };
    const timer = setTimeout(fetchGroups, 500); // Debounce 500ms
    return () => clearTimeout(timer);
  }, [companyCode]);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!selectedGroup) {
      setError("Choose a service group");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      await AuthAPI.registerEmployee({
        companyCode,
        serviceGroupId: selectedGroup as number,
        ...form
      });
      setSuccess("Account created! You can log in now.");
      setForm({ name: "", email: "", password: "" });
      setCompanyCode("");
      setGroups([]);
      setSelectedGroup("");
    } catch (err: any) {
      setError(err.response?.data?.message || "Unable to register employee");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper sx={{ maxWidth: 520, mx: "auto", p: 4 }}>
      <Typography variant="h5" mb={3}>
        Employee Self-Registration
      </Typography>
      {success && <Alert severity="success">{success}</Alert>}
      {error && <Alert severity="error">{error}</Alert>}
      <Box component="form" onSubmit={handleSubmit}>
        <Stack spacing={2}>
          <TextField
            label="Company code"
            value={companyCode}
            onChange={(e) => setCompanyCode(e.target.value.toUpperCase())}
            required
          />
          <FormControl fullWidth required error={!!error && !selectedGroup}>
            <InputLabel>Service group</InputLabel>
            <Select
              value={selectedGroup}
              label="Service group"
              onChange={(e) => {
                setSelectedGroup(e.target.value as number);
                setError(null); // Clear error when user selects a group
              }}
              disabled={loadingGroups || !groups.length || !companyCode}
              required
            >
              {loadingGroups ? (
                <MenuItem disabled>Loading groups...</MenuItem>
              ) : groups.length === 0 && companyCode ? (
                <MenuItem disabled>No groups available</MenuItem>
              ) : groups.length === 0 ? (
                <MenuItem disabled>Enter company code to see groups</MenuItem>
              ) : (
                groups.map((group) => (
                  <MenuItem key={group.id} value={group.id}>
                    {group.name}
                  </MenuItem>
                ))
              )}
            </Select>
          </FormControl>
          <TextField label="Full name" value={form.name} onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))} required />
          <TextField label="Email" value={form.email} onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))} required />
          <TextField
            label="Password"
            type="password"
            value={form.password}
            onChange={(e) => setForm((f) => ({ ...f, password: e.target.value }))}
            required
          />
          <Button type="submit" variant="contained" disabled={loading}>
            {loading ? "Submitting..." : "Register"}
          </Button>
        </Stack>
      </Box>
    </Paper>
  );
}

