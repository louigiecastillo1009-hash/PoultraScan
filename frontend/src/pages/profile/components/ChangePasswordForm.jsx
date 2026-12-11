import { useState } from 'react';
import { Link } from 'react-router-dom';
import { MdLock, MdLockOpen, MdSave, MdVisibility, MdVisibilityOff } from 'react-icons/md';

import { Button, Notice, TextField } from '../../../components/index';
import PasswordChecklist from '../../auth/components/PasswordChecklist';
import { evaluatePassword } from '../../auth/utils/passwordPolicy';

function ToggleVisibility({ visible, onToggle }) {
  const Icon = visible ? MdVisibilityOff : MdVisibility;
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-label={visible ? 'Hide passwords' : 'Show passwords'}
      className="flex h-9 w-9 items-center justify-center rounded-full text-muted transition-colors hover:bg-ink/5 hover:text-ink"
    >
      <Icon className="text-lg" aria-hidden="true" />
    </button>
  );
}

export default function ChangePasswordForm({ user, saving, error, onSubmit, onCancel }) {
  const [current, setCurrent] = useState('');
  const [next, setNext] = useState('');
  const [confirm, setConfirm] = useState('');
  const [visible, setVisible] = useState(false);
  const [localError, setLocalError] = useState('');

  const evaluation = evaluatePassword(next, { email: user?.email, fullname: user?.fullname });
  const mismatch = confirm.length > 0 && next !== confirm;
  const type = visible ? 'text' : 'password';

  const handleSubmit = (event) => {
    event.preventDefault();
    setLocalError('');
    if (!evaluation.isValid) {
      setLocalError('Choose a stronger password that meets the requirements below.');
      return;
    }
    if (next !== confirm) {
      setLocalError("Passwords don't match.");
      return;
    }
    onSubmit({ current_password: current, new_password: next });
  };

  const message = localError || error;

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      {message && <Notice tone="error">{message}</Notice>}

      <TextField
        label="Current Password"
        id="current-password"
        type={type}
        icon={MdLockOpen}
        value={current}
        onChange={(event) => setCurrent(event.target.value)}
        required
        autoComplete="current-password"
        trailing={<ToggleVisibility visible={visible} onToggle={() => setVisible((v) => !v)} />}
      />
      <div className="-mt-2 text-right">
        <Link
          to="/forgot-password"
          className="text-[11.5px] font-semibold text-olive underline-offset-4 transition-colors hover:text-ink hover:underline"
        >
          Forgot password?
        </Link>
      </div>

      <TextField
        label="New Password"
        id="new-password"
        type={type}
        icon={MdLock}
        value={next}
        onChange={(event) => setNext(event.target.value)}
        required
        autoComplete="new-password"
      />
      <PasswordChecklist password={next} evaluation={evaluation} />

      <TextField
        label="Confirm Password"
        id="confirm-password"
        type={type}
        icon={MdLock}
        value={confirm}
        onChange={(event) => setConfirm(event.target.value)}
        required
        autoComplete="new-password"
        error={mismatch ? "Passwords don't match." : undefined}
      />

      <div className="mt-2 flex flex-col gap-3 sm:flex-row">
        <Button type="submit" loading={saving} className="flex-1">
          {!saving && <MdSave className="text-lg" aria-hidden="true" />}
          {saving ? 'Saving...' : 'Update Password'}
        </Button>
        <Button type="button" variant="secondary" className="flex-1" onClick={onCancel} disabled={saving}>
          Cancel
        </Button>
      </div>
    </form>
  );
}
