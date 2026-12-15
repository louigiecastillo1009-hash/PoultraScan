const tones = {
  paper: 'border-line bg-paper text-ink shadow-card',
  white: 'border-line bg-white text-ink shadow-card',
  cream: 'border-line bg-cream-deep/60 text-ink',
  dark: 'border-ink bg-ink text-cream',
  outline: 'border-line-strong bg-transparent text-ink',
  'outline-strong': 'border-ink/30 bg-transparent text-ink',
};

const paddings = {
  none: '',
  sm: 'p-3 sm:p-4',
  md: 'p-4 sm:p-5',
  lg: 'p-5 sm:p-6',
  xl: 'p-6 sm:p-8',
};

const radii = {
  md: 'rounded-lg',
  lg: 'rounded-xl',
  xl: 'rounded-xl',
};

export default function Surface({
  as: Tag = 'section',
  tone = 'paper',
  padding = 'md',
  radius = 'lg',
  className = '',
  children,
  ...props
}) {
  return (
    <Tag
      className={`border ${tones[tone] || tones.paper} ${padding in paddings ? paddings[padding] : paddings.md} ${
        radii[radius] || radii.lg
      } ${className}`}
      {...props}
    >
      {children}
    </Tag>
  );
}
