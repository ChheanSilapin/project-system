

export const formatDate = (iso) => {
  try {
    return new Date(iso).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  } catch {
    return iso;
  }
};

export const getStatusColor = (status) => {
  switch (status?.toLowerCase()) {
    case 'planned': return 'secondary';
    case 'active': return 'success';
    case 'paused': return 'warning';
    case 'completed': return 'primary';
    default: return 'default';
  }
};
export const getTodayStr = () => new Date().toISOString().split('T')[0];
export const STATUS_OPTIONS = ["planned", "active", "paused", "completed"];