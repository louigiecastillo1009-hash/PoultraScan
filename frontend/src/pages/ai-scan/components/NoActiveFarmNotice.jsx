import { MdAgriculture } from 'react-icons/md';
import { useNavigate } from 'react-router-dom';

import { Button, EmptyState } from '../../../components/index';

export default function NoActiveFarmNotice() {
  const navigate = useNavigate();

  return (
    <EmptyState
      icon={MdAgriculture}
      title="No Farm Selected"
      description="Choose a farm for this scan."
      action={<Button onClick={() => navigate('/farm')}>Go to Farms</Button>}
    />
  );
}
