import { FiCheck, FiX } from "react-icons/fi";

const STRENGTH = [
  { text: "Weak", label: "text-[#B3261E]", bar: "bg-[#B3261E]" },
  { text: "Weak", label: "text-[#B3261E]", bar: "bg-[#B3261E]" },
  { text: "Fair", label: "text-[#8A6D1F]", bar: "bg-[#B1A03E]" },
  { text: "Fair", label: "text-[#8A6D1F]", bar: "bg-[#B1A03E]" },
  { text: "Good", label: "text-[#4D6938]", bar: "bg-[#6E8C56]" },
  { text: "Strong", label: "text-[#3F5C2E]", bar: "bg-[#3F5C2E]" },
];

export default function PasswordChecklist({ password, evaluation }) {
  const { rules, extraErrors, passedCount, isValid } = evaluation;
  const level = !password ? null : isValid ? STRENGTH[5] : STRENGTH[Math.min(passedCount, 4)];

  return (
    <div className="pt-1">
      <div className="flex items-center justify-between gap-3 px-1">
        <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[#6B6E58]">
          Password strength
        </span>
        <span aria-live="polite" className={`text-[11px] font-semibold ${level ? level.label : "text-[#6B6E58]"}`}>
          {level ? level.text : "Empty"}
        </span>
      </div>

      <div className="mt-2 flex h-1.5 gap-1.5" aria-hidden="true">
        {rules.map((rule, index) => (
          <span
            key={rule.id}
            className={`h-full flex-1 rounded-full transition-colors duration-300 ${
              level && passedCount > index ? level.bar : "bg-[#101107]/10"
            }`}
          />
        ))}
      </div>

      <ul className="mt-2.5 grid grid-cols-1 gap-x-3 gap-y-1 px-1 sm:grid-cols-2">
        {rules.map((rule) => (
          <li
            key={rule.id}
            className={`flex items-center gap-1.5 text-[11px] leading-5 ${
              rule.passed ? "text-[#3F5C2E]" : "text-[#6B6E58]"
            }`}
          >
            {rule.passed ? (
              <FiCheck aria-hidden="true" className="shrink-0" />
            ) : (
              <FiX aria-hidden="true" className="shrink-0 opacity-60" />
            )}
            <span>{rule.label}</span>
          </li>
        ))}
      </ul>

      {password &&
        extraErrors.map((msg) => (
          <p key={msg} className="mt-1 px-1 text-[11px] font-medium text-[#B3261E]">
            {msg}
          </p>
        ))}
    </div>
  );
}
