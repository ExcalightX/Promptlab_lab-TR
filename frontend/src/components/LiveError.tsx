import { Alert } from "./ui/Alert";

type LiveErrorProps = {
  id?: string;
  message: string | null;
};

export function LiveError({ id, message }: LiveErrorProps) {
  return (
    <Alert id={id} tone="error" focusOnShow>
      {message}
    </Alert>
  );
}
