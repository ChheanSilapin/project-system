
import Dialog from '@mui/material/Dialog';
import DialogTitle from '@mui/material/DialogTitle';
import DialogContent from '@mui/material/DialogContent';
import DialogActions from '@mui/material/DialogActions';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import CircularProgress from '@mui/material/CircularProgress';
import IconButton from '@mui/material/IconButton';
import Box from '@mui/material/Box';
import { X, AlertTriangle } from 'lucide-react';
import { useDeleteProjectMutation } from '../../hooks/mutation/useProject';

export default function DeleteModal({ open, onClose, project }) {
    const { mutate, isPending } = useDeleteProjectMutation();

    const handleDelete = () => {
        if (!project?.id) return;
        mutate(project.id, {
            onSuccess: () => {
                onClose();
            },
        });
    };

    return (
        <Dialog
            open={open}
            onClose={isPending ? undefined : onClose}
            maxWidth="xs"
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
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, color: 'error.main' }}>
                    <AlertTriangle size={20} />
                    Delete Project
                </Box>
                <IconButton size="small" onClick={onClose} sx={{ pointerEvents: isPending ? 'none' : 'auto' }}>
                    <X size={18} />
                </IconButton>
            </DialogTitle>

            <DialogContent sx={{ pt: '16px !important' }}>
                <Typography variant="body2" color="text.secondary">
                    Are you sure you want to delete <strong>{project?.project_name}</strong>?
                    This action cannot be undone.
                </Typography>
            </DialogContent>

            <DialogActions sx={{ px: 3, pb: 2 }}>
                <Button
                    onClick={onClose}
                    size="small"
                    color="inherit"
                    sx={{ pointerEvents: isPending ? 'none' : 'auto', opacity: isPending ? 0.7 : 1 }}
                >
                    Cancel
                </Button>
                <Button
                    onClick={handleDelete}
                    variant="contained"
                    color="error"
                    size="small"
                    sx={{ pointerEvents: isPending ? 'none' : 'auto', opacity: isPending ? 0.7 : 1 }}
                    startIcon={isPending ? <CircularProgress size={16} color="inherit" /> : null}
                >
                    {isPending ? 'Deleting…' : 'Delete'}
                </Button>
            </DialogActions>
        </Dialog>
    );
}
