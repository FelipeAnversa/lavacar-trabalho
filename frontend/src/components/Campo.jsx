import { useId } from "react";

/** Campo de formulário com <label> associado e mensagem de erro. `as` troca input por select etc. */
export default function Campo({ rotulo, erro, as: T = "input", children, ...p }) {
  const id = useId();
  return (
    <div className="campo">
      <label htmlFor={id}>{rotulo}</label>
      <T id={id} aria-invalid={!!erro} {...p}>{children}</T>
      {erro && <small className="erro" role="alert">{erro}</small>}
    </div>
  );
}
