class Collision():

    def Check_Collision(self, player_rect, walls):
        for wall in walls:
            
            if player_rect.colliderect(wall.rect):
                return True
            
        return False