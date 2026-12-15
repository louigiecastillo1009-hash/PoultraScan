import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { MdEdit, MdLogout, MdRefresh } from 'react-icons/md';

import {
  Button,
  Notice,
  PageHeader,
  PoultryScanLoader,
  Surface,
  TextField,
} from '../../../components/index';
import { useProfile } from '../hooks/useProfile';
import { ProfileAPI } from '../api/profileApi';
import { Avatar, AvatarModal, ChangePasswordForm, InfoRow } from '../components/index';

export default function Profile() {
  const navigate = useNavigate();
  const { user, loading, error, saving, saveError, updateProfile, refetch } = useProfile();

  const [isEditing, setIsEditing] = useState(false);
  const [form, setForm] = useState({ fullname: '', email: '' });
  const [successMsg, setSuccessMsg] = useState('');
  const [isChangingPassword, setIsChangingPassword] = useState(false);
  const [passwordSaving, setPasswordSaving] = useState(false);
  const [passwordError, setPasswordError] = useState('');
  const [loggingOut, setLoggingOut] = useState(false);

  const [avatarModalOpen, setAvatarModalOpen] = useState(false);
  const [uploadingAvatar, setUploadingAvatar] = useState(false);
  const [avatarError, setAvatarError] = useState('');

  useEffect(() => {
    if (user) {
      setForm({ fullname: user.fullname || '', email: user.email || '' });
    }
  }, [user]);

  const formatDate = (value) => {
    if (!value) return 'Not provided';
    return new Date(value).toLocaleDateString(undefined, {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  const handleChange = (event) => {
    setForm((previous) => ({ ...previous, [event.target.name]: event.target.value }));
  };

  const handleCancel = () => {
    if (user) {
      setForm({ fullname: user.fullname || '', email: user.email || '' });
    }
    setIsEditing(false);
  };

  const handleSave = async (event) => {
    event.preventDefault();
    setSuccessMsg('');
    try {
      await updateProfile(form);
      setSuccessMsg('Profile updated.');
      setIsEditing(false);
    } catch {
      // saveError already set by the hook
    }
  };

  const handleChangePassword = async (payload) => {
    if (!user?.id) return;
    setPasswordSaving(true);
    setPasswordError('');
    try {
      await ProfileAPI.changePassword(user.id, payload);
      setSuccessMsg('Password updated.');
      setIsChangingPassword(false);
    } catch (err) {
      setPasswordError(err.message || 'Couldn’t update password.');
    } finally {
      setPasswordSaving(false);
    }
  };

  const openAvatarModal = () => {
    setAvatarError('');
    setAvatarModalOpen(true);
  };

  const closeAvatarModal = () => {
    setAvatarModalOpen(false);
    setAvatarError('');
  };

  const handleSaveAvatarFile = async (file) => {
    if (!user?.id) return;
    setUploadingAvatar(true);
    setAvatarError('');
    try {
      await ProfileAPI.uploadAvatar(user.id, file);
      await refetch();
      closeAvatarModal();
    } catch (err) {
      setAvatarError(err.message || 'Couldn’t upload image.');
    } finally {
      setUploadingAvatar(false);
    }
  };

  const handleSaveAvatarIcon = async (iconKey) => {
    if (!user?.id) return;
    setUploadingAvatar(true);
    setAvatarError('');
    try {
      await ProfileAPI.updateProfile(user.id, { avatar_url: `icon:${iconKey}` });
      await refetch();
      closeAvatarModal();
    } catch (err) {
      setAvatarError(err.message || 'Couldn’t save icon.');
    } finally {
      setUploadingAvatar(false);
    }
  };

  const handleLogout = async () => {
    setLoggingOut(true);
    try {
      await ProfileAPI.logout();
    } catch {
      // proceed to login regardless
    } finally {
      navigate('/login');
    }
  };

  return (
    <div className="mx-auto flex w-full max-w-2xl flex-col gap-4">
      <PageHeader
        title="Profile"
        actions={
          <Button variant="danger-ghost" onClick={handleLogout} disabled={loggingOut}>
            <MdLogout className="text-lg" aria-hidden="true" />
            {loggingOut ? 'Logging out…' : 'Log out'}
          </Button>
        }
      />

      {loading && (
        <Surface className="flex min-h-[240px] items-center justify-center">
          <PoultryScanLoader label="Loading…" size={40} />
        </Surface>
      )}

      {error && !loading && (
        <Notice
          tone="error"
          title="Unable to load your profile."
          action={
            <Button variant="danger-ghost" size="sm" onClick={refetch}>
              <MdRefresh className="text-base" aria-hidden="true" />
              Retry
            </Button>
          }
        >
          {error}
        </Notice>
      )}

      {!loading && !error && user && (
        <>
          <Surface className="flex items-center gap-4">
            <Avatar
              fullname={user.fullname}
              avatarUrl={user.avatar_url}
              size="h-16 w-16 sm:h-20 sm:w-20"
              onClick={openAvatarModal}
              uploading={uploadingAvatar}
            />
            <div className="min-w-0 flex-1">
              <h2 className="truncate text-base font-semibold text-ink">{user.fullname || 'Unnamed user'}</h2>
              <p className="truncate text-[13px] text-muted">{user.email}</p>
              <Button variant="ghost" size="sm" className="-ml-2 mt-1" onClick={openAvatarModal}>
                Change photo
              </Button>
            </div>
          </Surface>

          <Surface padding="none" className="overflow-hidden">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line px-4 py-3">
              <h2 className="text-[15px] font-semibold text-ink">
                {isChangingPassword ? 'Change password' : 'Account details'}
              </h2>
              {!isEditing && !isChangingPassword && (
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => {
                    setSuccessMsg('');
                    setIsEditing(true);
                  }}
                >
                  <MdEdit className="text-base" aria-hidden="true" />
                  Edit
                </Button>
              )}
            </div>

            <div className="p-4">
              {successMsg && (
                <Notice tone="success" className="mb-4">
                  {successMsg}
                </Notice>
              )}
              {saveError && (
                <Notice tone="error" title="Could not save changes." className="mb-4">
                  {saveError}
                </Notice>
              )}

              {isChangingPassword ? (
                <ChangePasswordForm
                  user={user}
                  saving={passwordSaving}
                  error={passwordError}
                  onSubmit={handleChangePassword}
                  onCancel={() => {
                    setIsChangingPassword(false);
                    setPasswordError('');
                  }}
                />
              ) : !isEditing ? (
                <dl className="divide-y divide-line">
                  <InfoRow label="Full name" value={user.fullname} />
                  <InfoRow label="Email" value={user.email} />
                  <InfoRow label="Member since" value={formatDate(user.created_at)} />
                  <InfoRow
                    label="Password"
                    value="••••••••"
                    action={
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => {
                          setSuccessMsg('');
                          setPasswordError('');
                          setIsChangingPassword(true);
                        }}
                      >
                        Change
                      </Button>
                    }
                  />
                </dl>
              ) : (
                <form onSubmit={handleSave} className="flex flex-col gap-4">
                  <TextField
                    label="Full name"
                    id="fullname"
                    name="fullname"
                    type="text"
                    value={form.fullname}
                    onChange={handleChange}
                    required
                    autoComplete="name"
                  />

                  <TextField
                    label="Email"
                    id="email"
                    name="email"
                    type="email"
                    value={form.email}
                    onChange={handleChange}
                    required
                    autoComplete="email"
                  />

                  <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
                    <Button type="button" variant="secondary" onClick={handleCancel} disabled={saving}>
                      Cancel
                    </Button>
                    <Button type="submit" loading={saving}>
                      Save changes
                    </Button>
                  </div>
                </form>
              )}
            </div>
          </Surface>
        </>
      )}

      {avatarModalOpen && (
        <AvatarModal
          currentAvatarUrl={user?.avatar_url}
          onSaveFile={handleSaveAvatarFile}
          onSaveIcon={handleSaveAvatarIcon}
          onCancel={closeAvatarModal}
          saving={uploadingAvatar}
          error={avatarError}
        />
      )}
    </div>
  );
}
