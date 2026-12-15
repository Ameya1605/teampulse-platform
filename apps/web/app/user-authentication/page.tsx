import React, { useState } from 'react';
import { User, Lock, Loader2, AlertCircle } from 'lucide-react';

type LoginResponse = {
  token: string;
  user: { id: number; email: string; role: string };
};

const mockLogin = async (email: string, password: string): Promise<LoginResponse> => {
  await new Promise((r) => setTimeout(r, 1200));
  if (email === 'admin@example.com' && password === 'password') {
    return {
      token: 'mock-jwt-token',
      user: { id: 1, email, role: 'admin' },
    };
  }
  throw new Error('Invalid credentials');
};

export const AuthForm: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(null);
    try {
      const data = await mockLogin(email, password);
      localStorage.setItem('authToken', data.token);
      setSuccess('Logged in successfully!');
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 p-4">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-md space-y-6 rounded-xl bg-white p-8 shadow-lg border border-slate-200"
      >
        <h2 className="text-2xl font-semibold text-slate-800 text-center">
          Sign in to Teampulse
        </h2>

        {error && (
          <div className="flex items-center gap-2 rounded-md bg-rose-50 p-2 text-rose-600">
            <AlertCircle size={16} />
            <span className="text-sm">{error}</span>
          </div>
        )}

        {success && (
          <div className="flex items-center gap-2 rounded-md bg-emerald-50 p-2 text-emerald-600">
            <span className="text-sm">{success}</span>
          </div>
        )}

        <div className="relative">
          <User className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={20} />
          <input
            type="email"
            required
            placeholder="Email address"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded-xl border border-slate-300 bg-slate-50 py-3 pl-10 pr-4 text-slate-800 placeholder-slate-400 focus:border-slate-500 focus:outline-none"
          />
        </div>

        <div className="relative">
          <Lock className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={20} />
          <input
            type="password"
            required
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full rounded-xl border border-slate-300 bg-slate-50 py-3 pl-10 pr-4 text-slate-800 placeholder-slate-400 focus:border-slate-500 focus:outline-none"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-slate-800 py-3 font-medium text-white transition-colors hover:bg-slate-900 disabled:opacity-70"
        >
          {loading && <Loader2 className="animate-spin" size={20} />}
          {loading ? 'Signing in...' : 'Sign in'}
        </button>
      </form>
    </div>
  );
};