import * as React from "react";
import {
  Dialog,
  DialogTitle,
  DialogContent,
  TextField,
  Button,
  Stack,
  Alert,
} from "@mui/material";

export default function LoginDialog({
  open,
  onClose,
  onSuccess,
}: {
  open: boolean;
  onClose: () => void;
  onSuccess: (session: any) => void;
}) {
  const [isRegister, setIsRegister] = React.useState(false);

  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [error, setError] = React.useState("");

  // Simple validators
  const isValidEmail = (email: string) => /\S+@\S+\.\S+/.test(email);
  const isStrongPassword = (pwd: string) =>
    pwd.length >= 6 &&
    /[A-Z]/.test(pwd) &&
    /[0-9]/.test(pwd);

  const handleLogin = async () => {
    setError("");

    const response = await chrome.runtime.sendMessage({
      type: "LOGIN",
      email,
      password,
    });

    if (!response.ok) {
      setError(response.data?.error || response.error || "Login failed");
      return;
    }

    const data = response.data;

    onSuccess({
      user: {
        name: email.split("@")[0] || "User",
        email,
      },
    });

    onClose();
  };

  const handleRegister = async () => {
    setError("");

    // frontend validation
    if (!isValidEmail(email)) {
      setError("Please enter a valid email.");
      return;
    }

    if (!isStrongPassword(password)) {
      setError(
        "Password must be at least 8 characters and contain at least one digit and one uppercase letter."
      );
      return;
    }

    const response = await chrome.runtime.sendMessage({
      type: "REGISTER",
      email,
      password,
    });

    if (!response.ok) {
      setError(response.data?.error || response.error || "Registration failed");
      return;
    }

    // Auto-login after registration
    handleLogin();
  };

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="xs"
      fullWidth
      PaperProps={{
        sx: {
          width: 400,
          maxWidth: "100%",
        },
      }}
    >
      <DialogTitle>{isRegister ? "Register" : "Sign In"}</DialogTitle>

      <DialogContent
        sx={{
          overflow: "hidden",
        }}
      >
        <Stack spacing={2} sx={{ mt: 1, width: "100%" }}>
          <TextField
            label="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoFocus
          />

          <TextField
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          {error && (
            <Alert
              severity="error"
              sx={{
                whiteSpace: "normal",
                wordBreak: "break-word",
              }}
            >
              {error}
            </Alert>
          )}

          <Stack direction="row" spacing={2}>
            <Button
              variant="contained"
              fullWidth
              onClick={isRegister ? handleRegister : handleLogin}
            >
              {isRegister ? "Register" : "Sign In"}
            </Button>

            <Button
              variant="outlined"
              fullWidth
              onClick={() => {
                setIsRegister(!isRegister);
                setError("");
              }}
            >
              {isRegister ? "Back" : "Register"}
            </Button>
          </Stack>
        </Stack>
      </DialogContent>
    </Dialog>
  );
}
