const base =
  'inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-lg font-semibold transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sage disabled:pointer-events-none disabled:opacity-50';

const variants = {
  primary: 'bg-sage-dark text-white hover:bg-brand-700',
  sage: 'bg-sage-dark text-white hover:bg-brand-700',
  secondary: 'border border-line-strong bg-white text-ink hover:bg-cream-deep',
  ghost: 'text-soft hover:bg-ink/5 hover:text-ink',
  cream: 'bg-cream text-ink hover:bg-white',
  danger: 'bg-critical text-white hover:bg-[#8F1D17]',
  'danger-ghost': 'border border-[#E9C4BE] bg-white text-critical hover:bg-critical-soft',
  'dark-ghost': 'border border-cream/25 bg-transparent text-cream hover:bg-cream/10',
};

const sizes = {
  sm: 'min-h-9 px-3 text-xs sm:min-h-8',
  md: 'min-h-10 px-4 text-[13px]',
  lg: 'min-h-11 px-5 text-sm',
  icon: 'h-9 w-9 min-h-9 p-0',
};

function buttonStyles({ variant = 'primary', size = 'md', className = '' } = {}) {
  return [base, variants[variant] || variants.primary, sizes[size] || sizes.md, className]
    .filter(Boolean)
    .join(' ');
}

export default function Button({
  as: Tag = 'button',
  variant = 'primary',
  size = 'md',
  className = '',
  type = 'button',
  loading = false,
  disabled,
  children,
  ...props
}) {
  const isButton = Tag === 'button';

  return (
    <Tag
      type={isButton ? type : undefined}
      className={buttonStyles({ variant, size, className })}
      aria-busy={loading || undefined}
      {...(isButton ? { disabled: disabled || loading } : {})}
      {...props}
    >
      {loading && (
        <span
          className="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent"
          aria-hidden="true"
        />
      )}
      {children}
    </Tag>
  );
}
