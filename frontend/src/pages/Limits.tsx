import React from 'react';
import { Box, Typography, Card, CardContent } from '@mui/material';

const Limits: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>
        Risk Limits & Approvals
      </Typography>
      <Card>
        <CardContent>
          <Typography>Limit management and approval workflow</Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default Limits;
