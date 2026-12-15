import { Button, ModalShell } from './app/index';

const sizeMap = {
  sm: 'sm',
  md: 'md',
  lg: 'lg',
};

// Generic message / confirm dialog. `variant` only changes the confirm button: destructive ("error") confirms are red.
export default function AppModal({
  isOpen,
  onClose,
  title,
  variant = 'info',
  message,
  children,
  size = 'sm',
  onConfirm,
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  loading = false,
  confirmClassName,
  footer,
}) {
  const footerContent =
    footer ||
    (onConfirm ? (
      <div className="flex justify-end gap-2">
        <Button type="button" variant="secondary" onClick={onClose} data-autofocus>
          {cancelText}
        </Button>
        <Button
          type="button"
          variant={variant === 'error' ? 'danger' : 'primary'}
          className={confirmClassName || ''}
          onClick={onConfirm}
          loading={loading}
        >
          {confirmText}
        </Button>
      </div>
    ) : null);

  return (
    <ModalShell open={isOpen} onClose={onClose} title={title} size={sizeMap[size] || 'sm'} footer={footerContent}>
      {(message || children) && <div className="text-[13px] leading-5 text-soft">{message || children}</div>}
    </ModalShell>
  );
}
