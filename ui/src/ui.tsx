import React from "react";

export const Card: React.FC<React.PropsWithChildren<{className?: string}>> = ({children, className}) => (
  <div className={"bg-white rounded-2xl shadow p-0 " + (className || "")}>{children}</div>
);
export const CardContent: React.FC<React.PropsWithChildren<{className?: string}>> = ({children, className}) => (
  <div className={"p-4 " + (className || "")}>{children}</div>
);
export const Button: React.FC<React.ButtonHTMLAttributes<HTMLButtonElement>> = ({children, className, ...rest}) => (
  <button className={"px-3 py-2 rounded-2xl shadow active:translate-y-px bg-black text-white text-sm " + (className || "")} {...rest}>{children}</button>
);
