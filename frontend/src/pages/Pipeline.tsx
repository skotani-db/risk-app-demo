import React from 'react';
import { Box, Typography, Card, CardContent } from '@mui/material';

const Pipeline: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>
        Pipeline Monitoring
      </Typography>
      <Card>
        <CardContent>
          <Typography>Lakehouse Sync and Lakeflow pipeline status</Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default Pipeline;
