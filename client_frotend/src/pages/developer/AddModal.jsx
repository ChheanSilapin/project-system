import { useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import Dialog from '@mui/material/Dialog';
import DialogTitle from '@mui/material/DialogTitle';
import DialogContent from '@mui/material/DialogContent';
import DialogActions from '@mui/material/DialogActions';
import Button from '@mui/material/Button';
import TextField from '@mui/material/TextField';
import Box from '@mui/material/Box';
import CircularProgress from '@mui/material/CircularProgress';
import IconButton from '@mui/material/IconButton';
import { X } from 'lucide-react';
import { DeveloperSchema } from '../../schemas/Developer';
import { useDeveloperMutation } from '../../hooks/mutation/useDeveloper';

const defaultValues = {
  name: '',
  position: '',
  description: '',
};

export default function AddDeveloperModal({ open, onClose }) {
  const { mutate, isPending } = useDeveloperMutation();

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(DeveloperSchema),
    defaultValues,
  });

  // Reset form whenever the modal opens
  useEffect(() => {
    if (open) reset(defaultValues);
  }, [open, reset]);

  const onSubmit = (data) => {
    mutate(data, {
      onSuccess: () => {
        reset(defaultValues);
        onClose();
      },
    });
  };

  return (
    <Dialog
      open={open}
      onClose={isPending ? undefined : onClose}
      maxWidth="sm"
      fullWidth
      disableEnforceFocus
      disableRestoreFocus
      slotProps={{ paper: { sx: { borderRadius: 2 } } }}
    >
      <DialogTitle
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          pb: 1,
        }}
      >
        Add Developer
        <IconButton size="small" onClick={onClose} disabled={isPending}>
          <X size={18} />
        </IconButton>
      </DialogTitle>

      <Box component="form" onSubmit={handleSubmit(onSubmit)} noValidate>
        <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2.5, pt: 1 }}>
          <TextField
            label="Name"
            size="small"
            fullWidth
            autoFocus
            {...register('name')}
            error={!!errors.name}
            helperText={errors.name?.message}
            slotProps={{ input: { readOnly: isPending } }}
          />

          <TextField
            label="Position"
            size="small"
            fullWidth
            {...register('position')}
            error={!!errors.position}
            helperText={errors.position?.message}
            slotProps={{ input: { readOnly: isPending } }}
          />

          <TextField
            label="Description"
            size="small"
            fullWidth
            multiline
            minRows={3}
            {...register('description')}
            error={!!errors.description}
            helperText={errors.description?.message}
            slotProps={{ input: { readOnly: isPending } }}
          />
        </DialogContent>

        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={onClose} sx={{ pointerEvents: isPending ? 'none' : 'auto', opacity: isPending ? 0.7 : 1 }} size="small">
            Cancel
          </Button>
          <Button
            type="submit"
            variant="contained"
            size="small"
            sx={{
              pointerEvents: isPending ? 'none' : 'auto',
              opacity: isPending ? 0.7 : 1,
            }}
            startIcon={isPending ? <CircularProgress size={16} color="inherit" /> : null}
          >
            {isPending ? 'Creating…' : 'Create'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  );
}
