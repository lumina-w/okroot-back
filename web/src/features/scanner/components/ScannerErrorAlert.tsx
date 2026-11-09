import { Alert } from "@/shared/ui/Alert";

interface ScannerErrorAlertProps {
  message: string;
}

export function ScannerErrorAlert({ message }: ScannerErrorAlertProps) {
  return <Alert variant="destructive">{message}</Alert>;
}
