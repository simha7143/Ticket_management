import { type FormEvent, useState } from "react";
import {
  authenticateUser,
  registerUser,
} from "../services/ticketApi";
import type { User } from "../types/ticket";
import { ErrorMessage } from "./ErrorMessage";

interface AuthFormProps {
  onAuthenticated: (session: { accessToken: string; user: User }) => void;
}

export function AuthForm({ onAuthenticated }: AuthFormProps) {
  const [isRegistering, setIsRegistering] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      const session = isRegistering
        ? await registerUser({ name: name.trim(), email: email.trim(), password })
        : await authenticateUser(username.trim(), password);
      onAuthenticated(session);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section className="form-card auth-card" aria-labelledby="auth-heading">
      <h2 id="auth-heading">{isRegistering ? "Create an employee account" : "Sign in"}</h2>
      <p className="section-subtitle">
        {isRegistering
          ? "New accounts receive the employee role."
          : "Use your account name or email address."}
      </p>

      {error && <ErrorMessage message={error} />}

      <form onSubmit={(event) => void handleSubmit(event)} className="ticket-form">
        {isRegistering ? (
          <>
            <div className="form-field">
              <label htmlFor="register-name">Name</label>
              <input
                id="register-name"
                name="name"
                autoComplete="name"
                minLength={2}
                maxLength={100}
                required
                value={name}
                onChange={(event) => setName(event.target.value)}
              />
            </div>
            <div className="form-field">
              <label htmlFor="register-email">Email</label>
              <input
                id="register-email"
                name="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(event) => setEmail(event.target.value)}
              />
            </div>
          </>
        ) : (
          <div className="form-field">
            <label htmlFor="login-username">Name or email</label>
            <input
              id="login-username"
              name="username"
              autoComplete="username"
              required
              value={username}
              onChange={(event) => setUsername(event.target.value)}
            />
          </div>
        )}

        <div className="form-field">
          <label htmlFor="auth-password">Password</label>
          <input
            id="auth-password"
            name="password"
            type="password"
            autoComplete={isRegistering ? "new-password" : "current-password"}
            minLength={isRegistering ? 8 : undefined}
            maxLength={1024}
            required
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </div>

        <button type="submit" className="btn btn-primary" disabled={isSubmitting}>
          {isSubmitting
            ? "Please wait..."
            : isRegistering
              ? "Register and continue"
              : "Sign in"}
        </button>
      </form>

      <p className="auth-switch">
        {isRegistering ? "Already have an account?" : "New to the ticket system?"}{" "}
        <button
          type="button"
          className="auth-switch-button"
          onClick={() => {
            setError(null);
            setIsRegistering((value) => !value);
          }}
        >
          {isRegistering ? "Sign in" : "Create an account"}
        </button>
      </p>
    </section>
  );
}
